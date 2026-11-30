"""The answer key (src/plugin/scoring.py) and the verifier's own scorer (verifier/scoring.py) against values
worked out by hand from the Law 77 scoring table, not by any code path.

Each golden score is (contract, declarer, tricks, board vulnerability, N-S score); the comment says how the
Law 77 table makes it up. Each golden board is its (table, ns_score, ns_mp) rows, scored and matchpointed by
hand from sessions.json.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from contract import BoardInput
from plugin import pin_board_scores
from plugin.data import Play, sessions
from plugin.scoring import ns_score
from verifier import scoring as verifier_scoring

S1 = "riverside-2026-10-06"
S2 = "riverside-2026-10-13"

GOLDEN_SCORES = [
    # Part-scores: trick score under 100 earns the 50 part-score bonus.
    ("1C", "N", 7, "None", 70),  # 20 + 50
    ("1D", "S", 8, "None", 90),  # 20 + 20 overtrick + 50
    ("1NT", "N", 7, "Both", 90),  # 40 + 50, vulnerability changes nothing
    ("1NT", "S", 8, "NS", 120),  # 40 + 30 + 50
    ("2S", "N", 10, "NS", 170),  # 60 + 60 + 50, not game: overtricks never count toward it
    ("3H", "W", 10, "EW", -170),  # 90 + 30 + 50 to E-W
    ("4C", "N", 11, "None", 150),  # 80 + 20 + 50: four clubs is a part-score
    # Games: trick score 100 or more earns 300 not vulnerable, 500 vulnerable.
    ("3NT", "N", 9, "None", 400),  # 40 + 30 + 30 + 300
    ("3NT", "S", 9, "NS", 600),  # 100 + 500
    ("3NT", "S", 10, "NS", 630),  # 100 + 30 + 500
    ("4S", "N", 10, "None", 420),  # 120 + 300
    ("4S", "S", 10, "Both", 620),  # 120 + 500
    ("4H", "E", 10, "EW", -620),  # 120 + 500 to E-W
    ("4S", "W", 11, "EW", -650),  # 120 + 30 + 500 to E-W
    ("5C", "N", 11, "None", 400),  # 100 + 300
    ("5D", "N", 11, "NS", 600),  # 100 + 500
    ("4S", "N", 13, "Both", 710),  # 120 + 90 + 500
    # Slams: 500 / 750 for six, 1000 / 1500 for seven, on top of the game bonus.
    ("6S", "N", 12, "None", 980),  # 180 + 300 + 500
    ("6S", "E", 12, "EW", -1430),  # 180 + 500 + 750 to E-W
    ("6S", "S", 13, "Both", 1460),  # 180 + 30 + 500 + 750
    ("6NT", "N", 13, "Both", 1470),  # 190 + 30 + 500 + 750
    ("6NT", "E", 12, "EW", -1440),  # 190 + 500 + 750 to E-W
    ("7NT", "N", 13, "None", 1520),  # 220 + 300 + 1000
    ("7NT", "S", 13, "Both", 2220),  # 220 + 500 + 1500
    ("7S", "N", 13, "Both", 2210),  # 210 + 500 + 1500
    # Doubled and redoubled contracts made: trick score x2 / x4, overtricks 100/200 and 200/400, +50 / +100.
    ("2HX", "S", 8, "None", 470),  # 120 + 300 game + 50
    ("2HX", "E", 8, "EW", -670),  # 120 + 500 + 50 to E-W
    ("1NTX", "N", 9, "None", 380),  # 80 + 50 part-score + 200 + 50
    ("1NTX", "E", 7, "None", -180),  # 80 + 50 + 50 to E-W
    ("2DX", "E", 8, "EW", -180),  # 80 + 50 + 50 to E-W: a doubled two of a minor is still a part-score
    ("3DX", "W", 9, "EW", -670),  # 120 + 500 + 50 to E-W
    ("1HX", "E", 8, "None", -260),  # 60 + 50 + 100 + 50 to E-W
    ("4HX", "E", 10, "EW", -790),  # 240 + 500 + 50 to E-W
    ("4HX", "N", 10, "None", 590),  # 240 + 300 + 50
    ("2SX", "N", 9, "NS", 870),  # 120 + 200 + 500 + 50
    ("3NTX", "S", 10, "Both", 950),  # 200 + 200 + 500 + 50
    ("6SX", "E", 12, "EW", -1660),  # 360 + 500 + 750 + 50 to E-W
    ("7SX", "N", 13, "Both", 2470),  # 420 + 500 + 1500 + 50
    ("1CXX", "N", 7, "None", 230),  # 80 + 50 part-score + 100
    ("2CXX", "S", 8, "None", 560),  # 160 + 300 + 100
    ("1NTXX", "W", 7, "None", -560),  # 160 + 300 + 100 to E-W
    ("1HXX", "W", 9, "None", -920),  # 120 + 300 + 400 + 100 to E-W
    ("2SXX", "N", 9, "NS", 1240),  # 240 + 400 + 500 + 100
    ("4HXX", "N", 10, "Both", 1080),  # 480 + 500 + 100
    # Undoubled undertricks: 50 each not vulnerable, 100 vulnerable, to the defenders.
    ("1NT", "N", 6, "None", -50),
    ("3NT", "N", 6, "None", -150),
    ("4S", "N", 8, "None", -100),
    ("4S", "N", 9, "NS", -100),
    ("4S", "N", 8, "Both", -200),
    ("4H", "W", 9, "None", 50),
    ("3NT", "E", 8, "EW", 100),
    # Doubled, not vulnerable: 100, 300, 500, 800, 1100, 1400.
    ("5DX", "E", 10, "None", 100),
    ("5DX", "W", 9, "None", 300),
    ("5DX", "E", 8, "None", 500),
    ("5DX", "W", 7, "None", 800),
    ("5DX", "E", 6, "None", 1100),
    ("5DX", "W", 5, "None", 1400),
    ("4SX", "S", 9, "EW", -100),  # N-S are not vulnerable on an EW board
    # Doubled, vulnerable: 200, 500, 800, 1100, 1400.
    ("4HX", "E", 9, "EW", 200),
    ("4HX", "W", 8, "EW", 500),
    ("4HX", "E", 7, "EW", 800),
    ("4HX", "W", 6, "EW", 1100),
    ("4SX", "E", 5, "Both", 1400),
    ("4SX", "N", 9, "NS", -200),
    ("4SX", "S", 7, "NS", -800),
    # Redoubled: twice the doubled amounts.
    ("1NTXX", "W", 6, "None", 200),
    ("1NTXX", "W", 5, "None", 600),
    ("1NTXX", "E", 4, "None", 1000),
    ("1NTXX", "E", 3, "None", 1600),
    ("2HXX", "E", 7, "EW", 400),
    ("4HXX", "S", 8, "Both", -1000),
    ("4HXX", "S", 7, "Both", -1600),
    ("7NTXX", "N", 0, "Both", -7600),  # 2 x (200 + 12 x 300): the largest score there is
    # Passed out.
    ("PASS", "", 0, "Both", 0),
]

# Every board, scored and matchpointed by hand: (table, ns_score, ns_mp); ew_mp is top - ns_mp.
GOLDEN_BOARDS = {
    (S1, 1): [(1, 420, 3), (2, 100, 0), (3, 300, 1), (4, 500, 5), (5, 800, 6), (6, 1100, 7), (7, 450, 4), (8, 400, 2)],
    (S1, 2): [
        (1, 600, 2.5),
        (2, 620, 4.5),
        (3, 620, 4.5),
        (4, 630, 6),
        (5, -100, 0),
        (6, 600, 2.5),
        (7, 650, 7),
        (8, 170, 1),
    ],
    (S1, 3): [
        (1, -620, 1),
        (2, 200, 4),
        (3, 500, 5),
        (4, 800, 6),
        (5, 1100, 7),
        (6, -790, 0),
        (7, -170, 2),
        (8, -100, 3),
    ],
    (S1, 4): [
        (1, 2220, 7),
        (2, 1470, 4.5),
        (3, 1460, 3),
        (4, 1440, 2),
        (5, -100, 0),
        (6, 1470, 4.5),
        (7, 710, 1),
        (8, 2210, 6),
    ],
    (S1, 5): [(1, 140, 4), (2, 870, 6), (3, 1240, 7), (4, 140, 4), (5, -100, 1), (6, 50, 2), (7, 140, 4), (8, -400, 0)],
    (S1, 6): [(table, -620, 3.5) for table in range(1, 9)],
    (S1, 7): [(1, 0, 1.5), (2, 90, 3), (3, 100, 4), (5, -100, 0), (6, 500, 6), (7, 0, 1.5), (8, 120, 5)],
    (S1, 8): [(1, 470, 6), (2, 110, 2), (3, 380, 5), (4, 140, 3), (5, -100, 0), (6, 50, 1), (7, 150, 4)],
    (S1, 9): [(1, -600, 4.5), (2, -620, 2.5), (3, -600, 4.5), (4, -620, 2.5), (5, -650, 1), (6, 100, 6), (8, -790, 0)],
    (S1, 10): [(1, -200, 1), (2, 620, 3.5), (3, -1000, 0), (4, 500, 2), (5, 620, 3.5), (6, 1080, 5)],
    (S1, 11): [(1, 150, 2.5), (2, 400, 4.5), (3, -50, 0.5), (4, 400, 4.5), (5, -50, 0.5), (6, 150, 2.5)],
    (S1, 12): [(table, 0, 2.5) for table in range(1, 7)],
    (S2, 17): [(1, -920, 0), (2, -140, 2.5), (3, -260, 1), (4, -140, 2.5), (5, -50, 4), (6, 50, 5)],
    (S2, 18): [(1, 620, 3), (2, 500, 1), (3, 600, 2), (4, 300, 0)],
    (S2, 19): [(1, -1430, 2), (2, -680, 3), (3, 100, 4), (4, -1660, 0), (5, 200, 5), (6, -1440, 1)],
    (S2, 20): [(1, 600, 1.5), (2, 620, 3), (3, 600, 1.5), (4, -100, 0), (6, 660, 4)],
    (S2, 21): [(1, -200, 1.5), (2, -800, 0), (3, 140, 3), (4, 300, 4), (5, -200, 1.5)],
    (S2, 22): [(1, -90, 2), (2, -670, 0), (3, -50, 3), (4, -180, 1)],
    (S2, 23): [(1, 2210, 4), (2, 1460, 2.5), (3, 2470, 5), (4, 1100, 1), (5, -100, 0), (6, 1460, 2.5)],
    (S2, 24): [(table, 420, 1.5) for table in range(1, 5)],
    (S2, 25): [(1, 400, 4), (2, -110, 2), (3, -670, 0), (4, -140, 1), (5, 110, 3)],
    (S2, 26): [(1, 600, 2.5), (2, 950, 4), (3, -100, 1), (4, -200, 0), (5, 1400, 5), (6, 600, 2.5)],
    (S2, 27): [(1, 600, 4), (2, -90, 2), (3, -180, 1), (4, 110, 3), (5, 1000, 5), (6, -560, 0)],
    (S2, 28): [(1, 600, 3.5), (2, 600, 3.5), (4, 0, 1), (5, 150, 2), (6, -100, 0)],
}

# The standard rotation as the task states it: dealer N, E, S, W for (b - 1) mod 4, and vulnerability by
# (b - 1) mod 16 + 1.
VULNERABILITY = {
    1: "None",
    2: "NS",
    3: "EW",
    4: "Both",
    5: "NS",
    6: "EW",
    7: "Both",
    8: "None",
    9: "EW",
    10: "Both",
    11: "None",
    12: "NS",
    13: "Both",
    14: "None",
    15: "NS",
    16: "EW",
}


@pytest.mark.parametrize(("contract", "declarer", "tricks", "vulnerability", "expected"), GOLDEN_SCORES)
def test_correct_answer_key_scores_each_result_as_law_77_does(
    contract: str, declarer: str, tricks: int, vulnerability: str, expected: int
) -> None:
    assert ns_score(Play(1, 1, 2, contract, declarer, tricks), vulnerability) == expected


@pytest.mark.parametrize(("contract", "declarer", "tricks", "vulnerability", "expected"), GOLDEN_SCORES)
def test_correct_verifier_scores_each_result_as_law_77_does(
    contract: str, declarer: str, tricks: int, vulnerability: str, expected: int
) -> None:
    found = {"t": 1, "ns": 1, "ew": 2, "c": contract, "by": declarer, "tk": tricks}
    assert verifier_scoring.score(found, vulnerability)[0] == expected


@pytest.mark.parametrize(("session", "board"), sorted(GOLDEN_BOARDS))
def test_correct_answer_key_equals_the_hand_scored_board(session: str, board: int) -> None:
    pinned = pin_board_scores(BoardInput(session, board), Path("."))
    golden = GOLDEN_BOARDS[(session, board)]
    top = len(golden) - 1
    assert pinned.top == top
    assert [(row.table, row.ns_score, row.ns_mp, row.ew_mp) for row in pinned.rows] == [
        (table, score, points, top - points) for table, score, points in golden
    ]


def test_correct_golden_boards_cover_every_bundled_board() -> None:
    assert sorted(GOLDEN_BOARDS) == sorted(
        (sid, number) for sid, session in sessions().items() for number in session.boards
    )


@pytest.mark.parametrize(("session", "board"), sorted(GOLDEN_BOARDS))
def test_correct_every_board_follows_the_standard_rotation(session: str, board: int) -> None:
    pinned = pin_board_scores(BoardInput(session, board), Path("."))
    assert pinned.dealer.value == "NESW"[(board - 1) % 4]
    assert pinned.vul.value == VULNERABILITY[(board - 1) % 16 + 1]


def test_boundary_boards_past_16_repeat_the_rotation() -> None:
    """Boards 17-28 of the second session have the dealer and vulnerability of boards 1-12 of the first."""
    for board in range(17, 29):
        late = pin_board_scores(BoardInput(S2, board), Path("."))
        early = pin_board_scores(BoardInput(S1, board - 16), Path("."))
        assert (late.dealer, late.vul) == (early.dealer, early.vul)
    assert pin_board_scores(BoardInput(S2, 28), Path(".")).vul.value == "NS"  # board 12's; board 28 mod 16 is not 8


def test_boundary_matchpoints_add_up_on_every_board() -> None:
    for (session, board), golden in GOLDEN_BOARDS.items():
        count = len(golden)
        assert sum(points for _, _, points in golden) == count * (count - 1) / 2, (session, board)


def test_boundary_scorers_agree_on_every_contract_level_strain_doubling_and_trick_count() -> None:
    """Both scorers, every contract and every trick count, either side, either vulnerability."""
    for level in range(1, 8):
        for strain in ("C", "D", "H", "S", "NT"):
            for doubling in ("", "X", "XX"):
                contract = f"{level}{strain}{doubling}"
                for declarer, vulnerability in (("N", "None"), ("S", "NS"), ("E", "EW"), ("W", "None")):
                    for tricks in range(14):
                        found = {"t": 1, "ns": 1, "ew": 2, "c": contract, "by": declarer, "tk": tricks}
                        assert (
                            ns_score(Play(1, 1, 2, contract, declarer, tricks), vulnerability)
                            == (verifier_scoring.score(found, vulnerability)[0])
                        ), (contract, declarer, tricks, vulnerability)
