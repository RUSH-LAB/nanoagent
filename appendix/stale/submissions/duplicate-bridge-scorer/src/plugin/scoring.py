"""pin_board_scores, the answer key: every table's North-South score under Law 77 of the Laws of Duplicate
Bridge (2017), then matchpoints, computed plainly.

Made (tricks >= level + 6): trick score = (level x 20 for C/D, 30 for H/S; NT 40 + 30 per later level) x 2
doubled, x 4 redoubled; overtricks 20 C/D, 30 H/S/NT undoubled, 100 (200 vulnerable) doubled, 200 (400)
redoubled; game bonus 300 (500) when the trick score is 100 or more, else 50; small slam 500 (750), grand
slam 1000 (1500); 50 for making a doubled contract, 100 for a redoubled one.

Defeated: per undertrick 50 (100 vulnerable) undoubled; doubled not vulnerable 100, 200, 200, then 300
each; doubled vulnerable 200, then 300 each; redoubled twice doubled. The defenders score it.

The vulnerability is the declaring side's. North-South's score is + when N-S score, - when E-W do, 0 when
passed out. Matchpoints: 1 per other table with a lower N-S score, 0.5 per equal one; E-W get top - N-S.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from pathlib import Path

from contract import BoardInput, PinnedScoresOutput, ScoreRow, Seat, Vulnerability
from plugin.boards import result_of
from plugin.data import Contract, Play, data_sha256, find_board, read_contract

PER_TRICK = {"C": 20, "D": 20, "H": 30, "S": 30, "NT": 30}
NT_FIRST_TRICK_EXTRA = 10
# By doubling (0, 1, 2): what an overtrick earns not vulnerable / vulnerable (None: its trick value).
OVERTRICK = {0: (None, None), 1: (100, 200), 2: (200, 400)}
GAME = (300, 500)  # not vulnerable, vulnerable
PART_SCORE = 50
SLAM = {6: (500, 750), 7: (1000, 1500)}
INSULT = {0: 0, 1: 50, 2: 100}  # for making a doubled / redoubled contract


def made_score(contract: Contract, overtricks: int, vulnerable: bool) -> int:
    """What the declaring side scores for making ``contract`` with ``overtricks``."""
    multiplier = 2**contract.doubling
    trick_value = PER_TRICK[contract.strain]
    nt_extra = NT_FIRST_TRICK_EXTRA if contract.strain == "NT" else 0
    trick_score = (contract.level * trick_value + nt_extra) * multiplier
    overtrick_value = OVERTRICK[contract.doubling][vulnerable] or trick_value
    bonus = GAME[vulnerable] if trick_score >= 100 else PART_SCORE
    slam = SLAM[contract.level][vulnerable] if contract.level in SLAM else 0
    return trick_score + overtricks * overtrick_value + bonus + slam + INSULT[contract.doubling]


def penalty(contract: Contract, undertricks: int, vulnerable: bool) -> int:
    """What the defenders score when ``contract`` goes ``undertricks`` down."""
    if contract.doubling == 0:
        return undertricks * (100 if vulnerable else 50)
    if vulnerable:
        doubled = 200 + 300 * (undertricks - 1)
    else:
        doubled = 100 + 200 * min(undertricks - 1, 2) + 300 * max(undertricks - 3, 0)
    return doubled * contract.doubling


def ns_score(play: Play, vulnerability: str) -> int:
    """North-South's score at one table: + for N-S, - for E-W, 0 when passed out."""
    contract = read_contract(play.contract)
    if contract is None:
        return 0
    side = "NS" if play.declarer in ("N", "S") else "EW"
    vulnerable = vulnerability in ("Both", side)
    needed = contract.level + 6
    if play.tricks >= needed:
        declarer_side = made_score(contract, play.tricks - needed, vulnerable)
    else:
        declarer_side = -penalty(contract, needed - play.tricks, vulnerable)
    return declarer_side if side == "NS" else -declarer_side


def matchpoints(scores: list[int]) -> list[float]:
    """Each table's N-S matchpoints: the tables below it, plus half of those level with it but itself."""
    ordered = sorted(scores)
    found = []
    for score in scores:
        below = bisect_left(ordered, score)
        level = bisect_right(ordered, score) - below - 1
        found.append(below + level / 2)
    return found


def pin_board_scores(given: BoardInput, workspace: Path) -> PinnedScoresOutput:
    """The correct rows for the board, with the dealer, the vulnerability, the results and the data's sha256."""
    board = find_board(given.session, given.board)
    scores = [ns_score(play, board.vulnerability) for play in board.plays]
    top = len(scores) - 1
    rows = [
        ScoreRow(table=play.table, ns_score=score, ns_mp=points, ew_mp=top - points)
        for play, score, points in zip(board.plays, scores, matchpoints(scores), strict=True)
    ]
    return PinnedScoresOutput(
        session=board.session,
        board=board.number,
        dealer=Seat(board.dealer),
        vul=Vulnerability(board.vulnerability),
        top=top,
        rows=rows,
        results=[result_of(play) for play in board.plays],
        data_sha256=data_sha256(),
    )
