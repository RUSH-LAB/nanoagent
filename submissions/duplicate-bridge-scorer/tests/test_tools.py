from __future__ import annotations

import json
import math
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

from contract import (
    TOOLS,
    BoardInput,
    BoardOutput,
    ListSessionsInput,
    PinnedScoresOutput,
    SaveScoresInput,
    ScoresOutput,
    SessionsOutput,
    Tool,
)
from plugin import data, get_board, list_sessions, pin_board_scores, save_scores
from plugin.__main__ import IMPLEMENTATIONS
from plugin.data import data_sha256, read_contract, sessions

# The bundled data's sha256, as the README records it: a changed dataset fails here first.
DATA_SHA256 = "5a15de80e52a693ba8432a10b8026a769f86fee799573897a529c10b39ca65fd"
S1 = "riverside-2026-10-06"
S2 = "riverside-2026-10-13"


def scores(session: str = S1, board: int = 2, **changes) -> dict:
    """The answer key's rows for a board as a save_scores input, with ``changes`` applied."""
    pinned = plain_output(pin_board_scores(BoardInput(session, board), Path(".")))
    return {"session": session, "board": board, "top": pinned["top"], "rows": pinned["rows"]} | changes


def test_correct_bundled_data_is_the_documented_file() -> None:
    assert data_sha256() == DATA_SHA256


def test_correct_server_implements_every_tool() -> None:
    assert set(IMPLEMENTATIONS) == set(Tool) == set(TOOLS)


def test_correct_data_loads_two_sessions_with_their_boards_and_tables() -> None:
    found = sessions()
    assert sorted(found) == [S1, S2]
    assert list(found[S1].boards) == list(range(1, 13))
    assert list(found[S2].boards) == list(range(17, 29))
    assert {len(board.plays) for board in found[S1].boards.values()} == {6, 7, 8}
    assert {len(board.plays) for board in found[S2].boards.values()} == {4, 5, 6}
    assert [play.table for play in found[S1].boards[7].plays] == [1, 2, 3, 5, 6, 7, 8]  # table 4 did not play it


def test_correct_list_sessions_gives_each_board_s_table_count(tmp_path: Path) -> None:
    listed = list_sessions(ListSessionsInput(), tmp_path)
    first, second = listed.sessions
    assert (first.id, second.id) == (S1, S2)
    assert "fictional" in first.name
    assert [(board.board, board.tables) for board in first.boards][:8] == [(n, 8) for n in range(1, 7)] + [
        (7, 7),
        (8, 7),
    ]
    assert [(board.board, board.tables) for board in second.boards][:2] == [(17, 6), (18, 4)]
    assert build_output(plain_output(listed), SessionsOutput) == listed


def test_correct_get_board_shows_dealer_vulnerability_and_every_result(tmp_path: Path) -> None:
    shown = get_board(BoardInput(S1, 7), tmp_path)
    assert (shown.dealer.value, shown.vul.value) == ("S", "Both")
    assert [result.t for result in shown.results] == [1, 2, 3, 5, 6, 7, 8]
    passed = shown.results[0]
    assert (passed.ns, passed.ew, passed.c, passed.by, passed.tk) == (1, 15, "PASS", "", 0)
    doubled = shown.results[4]
    assert (doubled.t, doubled.c, doubled.by, doubled.tk) == (6, "2HX", "W", 6)
    assert "tk tricks won by declarer" in shown.legend
    assert build_output(plain_output(shown), BoardOutput) == shown


def test_boundary_tool_outputs_stay_compact(tmp_path: Path) -> None:
    """The agent reads them within a 2,048-token reply budget, and re-emits the scores in submit."""
    assert len(json.dumps(plain_output(list_sessions(ListSessionsInput(), tmp_path)))) < 1_200
    for session, board in ((S1, 1), (S1, 4), (S2, 23)):
        assert len(json.dumps(plain_output(get_board(BoardInput(session, board), tmp_path)))) < 1_000
        saved = save_scores(build_output(scores(session, board), SaveScoresInput), tmp_path)
        assert len(json.dumps(plain_output(saved))) < 700


def test_correct_save_scores_writes_what_it_returns(tmp_path: Path) -> None:
    given = build_output(scores(), SaveScoresInput)
    saved = save_scores(given, tmp_path)
    assert saved.path == f"scores/{S1}-board2.json"
    on_disk = json.loads((tmp_path / saved.path).read_text())
    assert on_disk == {key: value for key, value in plain_output(saved).items() if key != "path"}
    assert build_output(plain_output(saved), ScoresOutput) == saved


def test_correct_save_scores_replaces_an_earlier_save(tmp_path: Path) -> None:
    first = scores()
    first["rows"][7]["ns_score"] = 620  # a wrong score, saved first
    save_scores(build_output(first, SaveScoresInput), tmp_path)
    saved = save_scores(build_output(scores(), SaveScoresInput), tmp_path)
    assert json.loads((tmp_path / saved.path).read_text())["rows"][7]["ns_score"] == 170


def test_correct_whole_matchpoints_round_trip_as_floats(tmp_path: Path) -> None:
    """slimconfig takes a JSON 3 for a float field as 3.0: the saved file and the output agree."""
    given = scores()
    for row in given["rows"]:
        if row["ns_mp"] == int(row["ns_mp"]):
            row["ns_mp"], row["ew_mp"] = int(row["ns_mp"]), int(row["ew_mp"])
    saved = save_scores(build_output(given, SaveScoresInput), tmp_path)
    assert saved.rows[3].ns_mp == 6.0 and isinstance(saved.rows[3].ns_mp, float)
    assert json.loads((tmp_path / saved.path).read_text())["rows"][3]["ns_mp"] == 6.0
    pinned = pin_board_scores(BoardInput(S1, 2), tmp_path)
    assert build_output(plain_output(pinned), PinnedScoresOutput) == pinned


def test_correct_save_scores_does_not_judge_values(tmp_path: Path) -> None:
    """Wrong but well-shaped scores are saved: judging them is the verifier's job."""
    given = scores()
    given["rows"][0] |= {"ns_score": -600, "ns_mp": 7.0, "ew_mp": 0.0}
    assert save_scores(build_output(given, SaveScoresInput), tmp_path).rows[0].ns_score == -600


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"session": "riverside-2026-10-20"}, "unknown session"),
        ({"board": 13}, "has no board 13: its boards are 1 to 12"),
        ({"board": 0}, "has no board 0"),
    ],
)
def test_malformed_unknown_session_or_board_is_refused(tmp_path: Path, changes: dict, message: str) -> None:
    given = scores() | changes
    with pytest.raises(ValueError, match=message):
        save_scores(build_output(given, SaveScoresInput), tmp_path)
    with pytest.raises(ValueError, match=message):
        get_board(BoardInput(given["session"], given["board"]), tmp_path)
    with pytest.raises(ValueError, match=message):
        pin_board_scores(BoardInput(given["session"], given["board"]), tmp_path)


def test_malformed_board_of_the_other_session_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="riverside-2026-10-13 has no board 5: its boards are 17 to 28"):
        pin_board_scores(BoardInput(S2, 5), tmp_path)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda rows: rows[:-1], "rows must give tables"),
        (lambda rows: [rows[1], rows[0], *rows[2:]], "rows must give tables"),
        (lambda rows: rows + [rows[-1]], "rows must give tables"),
        (lambda rows: [], "rows must give tables"),
        (lambda rows: [rows[0] | {"ns_score": 625}, *rows[1:]], "ns_score 625 is not a multiple of 10"),
        (lambda rows: [rows[0] | {"ns_score": 7610}, *rows[1:]], "ns_score 7610 is not a multiple of 10"),
        (lambda rows: [rows[0] | {"ns_mp": 2.25}, *rows[1:]], "ns_mp 2.25 must be a multiple of 0.5"),
        (lambda rows: [rows[0] | {"ew_mp": 7.5}, *rows[1:]], "ew_mp 7.5 must be a multiple of 0.5 from 0 to top 7"),
        (lambda rows: [rows[0] | {"ns_mp": -0.5}, *rows[1:]], "ns_mp -0.5 must be"),
        (lambda rows: [rows[0] | {"ns_mp": math.nan}, *rows[1:]], "ns_mp nan must be"),
        (lambda rows: [rows[0] | {"ew_mp": math.inf}, *rows[1:]], "ew_mp inf must be"),
    ],
)
def test_malformed_save_input_shape_is_refused(tmp_path: Path, change, message: str) -> None:
    given = scores()
    given["rows"] = change(given["rows"])
    with pytest.raises(ValueError, match=message):
        save_scores(build_output(given, SaveScoresInput), tmp_path)
    assert not (tmp_path / "scores").exists()


def test_malformed_negative_top_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="top cannot be negative"):
        save_scores(build_output(scores(top=-1), SaveScoresInput), tmp_path)


def test_boundary_save_takes_the_rows_of_a_board_with_a_missing_table(tmp_path: Path) -> None:
    saved = save_scores(build_output(scores(S2, 28), SaveScoresInput), tmp_path)
    assert [row.table for row in saved.rows] == [1, 2, 4, 5, 6] and saved.top == 4
    renumbered = scores(S2, 28)
    for table, row in enumerate(renumbered["rows"], 1):
        row["table"] = table
    with pytest.raises(ValueError, match=r"rows must give tables \[1, 2, 4, 5, 6\]"):
        save_scores(build_output(renumbered, SaveScoresInput), tmp_path)


@pytest.mark.parametrize(
    ("text", "expected"),
    [("PASS", None), ("3NT", (3, "NT", 0)), ("4SX", (4, "S", 1)), ("6HXX", (6, "H", 2)), ("1C", (1, "C", 0))],
)
def test_correct_contracts_are_read(text: str, expected) -> None:
    contract = read_contract(text)
    assert (contract and (contract.level, contract.strain, contract.doubling)) == expected


@pytest.mark.parametrize("text", ["8S", "0NT", "3N", "4SXXX", "pass", "3nt", "4 S", "", "4SDBL"])
def test_malformed_contracts_are_refused(text: str) -> None:
    with pytest.raises(ValueError, match="is not PASS or level"):
        read_contract(text)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda board: board | {"vulnerability": "NS"}, "must be the standard rotation's"),
        (lambda board: board | {"dealer": "E"}, "must be the standard rotation's"),
        (lambda board: board | {"results": board["results"][::-1]}, "different positive tables in increasing order"),
        (lambda board: board | {"results": []}, "different positive tables in increasing order"),
        (lambda board: board | {"results": [board["results"][0] | {"contract": "4SXXX"}]}, "is not PASS or level"),
        (lambda board: board | {"results": [board["results"][0] | {"tricks": 14}]}, "tricks 0 to 13"),
        (lambda board: board | {"results": [board["results"][0] | {"declarer": ""}]}, "declarer must be N, E, S or W"),
        (lambda board: board | {"results": [board["results"][0] | {"contract": "PASS"}]}, "no declarer and 0 tricks"),
        (lambda board: board | {"results": [board["results"][0] | {"tricks": 10.0}]}, "must be integers"),
        (
            lambda board: board | {"results": [board["results"][0], board["results"][1] | {"ew_pair": 9}]},
            "a pair plays the board twice",
        ),
    ],
)
def test_malformed_data_file_is_refused_on_load(tmp_path: Path, monkeypatch, change, message: str) -> None:
    raw = json.loads(data.DATA.read_text())
    raw["sessions"][0]["boards"][0] = change(raw["sessions"][0]["boards"][0])
    broken = tmp_path / "sessions.json"
    broken.write_text(json.dumps(raw))
    monkeypatch.setattr(data, "DATA", broken)
    data.sessions.cache_clear()
    try:
        with pytest.raises(ValueError, match=message):
            data.sessions()
    finally:
        data.sessions.cache_clear()
