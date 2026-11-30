"""The verifier, called as NanoAgent calls it: every value built into its contract class from JSON."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import TASKS, TOOLS, BoardInput, PinnedScoresOutput, SaveScoresInput, Task, Tool
from plugin import get_board, list_sessions, pin_board_scores, save_scores
from plugin.data import sessions

S1 = "riverside-2026-10-06"
S2 = "riverside-2026-10-13"
EVERY_BOARD = [(sid, number) for sid, session in sessions().items() for number in session.boards]
CHECKS = ["reference", "echo", "saved-file", "file-matches", "tables", "top", "ns-scores", "matchpoints", "mp-sums"]


def task(session: str = S1, board: int = 2) -> dict:
    return {"session": session, "board": board}


def pinned(arguments: dict) -> dict:
    return plain_output(pin_board_scores(build_output(arguments, BoardInput), Path(".")))


def saved(arguments: dict, workspace: Path, *, rows: list[dict] | None = None, top: int | None = None) -> dict:
    """What save_scores returns for some rows (the answer key's unless given), as the agent submits it."""
    key = pinned(arguments)
    given = arguments | {"top": key["top"] if top is None else top, "rows": key["rows"] if rows is None else rows}
    return plain_output(save_scores(build_output(given, SaveScoresInput), workspace))


def verify(arguments: dict, output: dict, workspace: Path, reference: dict | None | str = "pin") -> dict:
    given, made = TASKS[Task.SCORE_BOARD]
    reference = pinned(arguments) if reference == "pin" else reference
    pinned_reference = None if reference is None else build_output(reference, PinnedScoresOutput)
    verdict = verifier.verify_task(
        "score-board", build_output(arguments, given), build_output(output, made), pinned_reference, str(workspace)
    )
    json.dumps(verdict, allow_nan=False)  # every verdict is strict JSON, NaN and infinity included
    assert 0.0 <= verdict["score"] <= 1.0
    assert verdict["valid"] is (verdict["score"] == 1.0)
    return verdict


def failing(verdict: dict) -> list[str]:
    return [check["id"] for check in verdict["details"]["checks"] if check["ok"] is not True]


def check(verdict: dict, identifier: str) -> dict:
    return next(one for one in verdict["details"]["checks"] if one["id"] == identifier)


def verify_input(tool: str, value: dict) -> dict:
    return verifier.verify_input(tool, build_output(value, TOOLS[Tool(tool)][0]))


def rescored(rows: list[dict], top: int, changes: dict[int, int]) -> list[dict]:
    """``rows`` with some tables' ns_score changed (table -> score) and every table's matchpoints recomputed
    from those scores, as an agent that got a score wrong but matchpointed its own scores right would."""
    rows = [dict(row) | ({"ns_score": changes[row["table"]]} if row["table"] in changes else {}) for row in rows]
    for row in rows:
        points = sum(
            1.0 if other["ns_score"] < row["ns_score"] else 0.5
            for other in rows
            if other is not row and other["ns_score"] <= row["ns_score"]
        )
        row |= {"ns_mp": points, "ew_mp": top - points}
    return rows


def written(workspace: Path, output: dict) -> dict:
    """``output`` with its file rewritten to hold it, as if save_scores had saved exactly it."""
    (workspace / output["path"]).write_text(json.dumps({k: v for k, v in output.items() if k != "path"}))
    return output


# --- correct ---------------------------------------------------------------------------------------


@pytest.mark.parametrize(("session", "board"), EVERY_BOARD)
def test_correct_the_saved_answer_key_passes_every_check(tmp_path: Path, session: str, board: int) -> None:
    arguments = task(session, board)
    verdict = verify(arguments, saved(arguments, tmp_path), tmp_path)
    assert verdict["valid"] is True and verdict["score"] == 1.0, verdict["message"]
    assert [one["id"] for one in verdict["details"]["checks"]] == CHECKS
    assert verdict["message"].startswith(f"All 9 checks hold for {session} board {board}")


def test_correct_success_message_lists_every_table(tmp_path: Path) -> None:
    arguments = task()
    verdict = verify(arguments, saved(arguments, tmp_path), tmp_path)
    assert verdict["message"] == (
        "All 9 checks hold for riverside-2026-10-06 board 2 (dealer E, vul NS, 8 tables, top 7):"
        " t1 600 2.5, t2 620 4.5, t3 620 4.5, t4 630 6, t5 -100 0, t6 600 2.5, t7 650 7, t8 170 1"
    )
    assert verdict["details"]["rows_correct"] == "8/8"
    assert (
        verdict["details"]["score_lines"][7]
        == "t8 2S+2 by N, vul: 60 tricks + 60 for 2 overtricks + 50 part-score = 170 to N-S"
    )


def test_correct_whole_matchpoints_submitted_as_integers_pass(tmp_path: Path) -> None:
    arguments = task(S1, 1)
    output = saved(arguments, tmp_path)
    output["rows"] = [row | {"ns_mp": int(row["ns_mp"]), "ew_mp": int(row["ew_mp"])} for row in output["rows"]]
    assert verify(arguments, output, tmp_path)["valid"] is True


def test_correct_verdict_is_the_same_twice(tmp_path: Path) -> None:
    arguments = task()
    output = saved(arguments, tmp_path, top=8)
    assert verify(arguments, output, tmp_path) == verify(arguments, output, tmp_path)


def test_correct_each_tool_s_output_is_approved(tmp_path: Path) -> None:
    listed = plain_output(list_sessions(build_output({}, TOOLS[Tool.LIST_SESSIONS][0]), tmp_path))
    assert verifier.verify_output(
        "list_sessions", None, build_output(listed, TOOLS[Tool.LIST_SESSIONS][1]), str(tmp_path)
    )["valid"]
    given, made = TOOLS[Tool.GET_BOARD]
    for arguments in (task(S1, 7), task(S2, 28)):
        shown = plain_output(get_board(build_output(arguments, given), tmp_path))
        assert verifier.verify_output(
            "get_board", build_output(arguments, given), build_output(shown, made), str(tmp_path)
        )["valid"]
        # The tool task get-board is judged as its tool is.
        assert verifier.verify_task(
            "get-board", build_output(arguments, given), build_output(shown, made), None, str(tmp_path)
        )["valid"]
    arguments = task()
    output = saved(arguments, tmp_path)
    save_input = build_output({k: v for k, v in output.items() if k != "path"}, SaveScoresInput)
    assert verify_input("save_scores", {k: v for k, v in output.items() if k != "path"})["valid"]
    assert verifier.verify_output(
        "save_scores", save_input, build_output(output, TOOLS[Tool.SAVE_SCORES][1]), str(tmp_path)
    )["valid"]
    key = build_output(pinned(arguments), PinnedScoresOutput)
    assert verifier.verify_output("pin_board_scores", build_output(arguments, BoardInput), key, str(tmp_path))["valid"]
    assert verify_input("list_sessions", {})["valid"] and verify_input("pin_board_scores", arguments)["valid"]


# --- incorrect -------------------------------------------------------------------------------------


def test_incorrect_wrong_sign_for_an_east_west_declarer(tmp_path: Path) -> None:
    arguments = task(S1, 3)  # 4H= by E, vul: 620 to E-W, so N-S -620
    rows = rescored(pinned(arguments)["rows"], 7, {1: 620, 6: 790, 7: 170})
    verdict = verify(arguments, saved(arguments, tmp_path, rows=rows), tmp_path)
    assert failing(verdict) == ["ns-scores", "matchpoints"]
    assert verdict["message"].startswith(
        "ns-scores: A table's ns_score is not its Law 77 score: table 1: ns_score 620"
        " (expected -620: 4H= by E, vul: 120 tricks + 500 game = 620 to E-W)"
    )
    assert check(verdict, "mp-sums")["ok"] is True  # its matchpoints follow from its own scores
    assert verdict["details"]["rows_correct"] == "2/8"  # only tables 4 and 5 keep their matchpoints


def test_incorrect_three_down_doubled_not_vulnerable_as_600(tmp_path: Path) -> None:
    arguments = task(S2, 18)  # 5DX by W, 8 tricks: 100 + 200 + 200 = 500; 600 ties 3NT= vul at table 3
    rows = rescored(pinned(arguments)["rows"], 3, {2: 600})
    verdict = verify(arguments, saved(arguments, tmp_path, rows=rows), tmp_path)
    assert failing(verdict) == ["ns-scores", "matchpoints"]
    assert "table 2: ns_score 600 (expected 500: 5DX by W -3, not vul: 100+200+200 = 500 to N-S)" in verdict["message"]
    matchpoints = check(verdict, "matchpoints")["message"]
    assert "table 2 (ns_score 500): ns_mp 1.5 (expected 1), ew_mp 1.5 (expected 2)" in matchpoints
    assert "table 3 (ns_score 600): ns_mp 1.5 (expected 2), ew_mp 1.5 (expected 1)" in matchpoints
    assert verdict["score"] == pytest.approx(3 / 5)  # tables 1 and 4 and the top are right


def test_incorrect_forgot_the_bonus_for_making_a_doubled_contract(tmp_path: Path) -> None:
    arguments = task(S1, 3)  # table 6: 4HX= by E, vul: 240 + 500 + 50 = 790 to E-W
    rows = pinned(arguments)["rows"]
    rows[5]["ns_score"] = -740  # still the lowest score, so the matchpoints stay right
    verdict = verify(arguments, saved(arguments, tmp_path, rows=rows), tmp_path)
    assert failing(verdict) == ["ns-scores"]
    assert verdict["message"] == (
        "ns-scores: A table's ns_score is not its Law 77 score: table 6: ns_score -740 (expected -790: 4HX= by E,"
        " vul: 240 tricks + 500 game + 50 for making it doubled = 790 to E-W)"
    )
    assert verdict["score"] == pytest.approx(8 / 9)


def test_incorrect_game_bonus_on_an_undoubled_part_score(tmp_path: Path) -> None:
    arguments = task()  # table 8: 2S+2 vul is 60 + 60 + 50 = 170, not 620
    rows = rescored(pinned(arguments)["rows"], 7, {8: 620})
    verdict = verify(arguments, saved(arguments, tmp_path, rows=rows), tmp_path)
    assert failing(verdict) == ["ns-scores", "matchpoints"]
    assert "60 tricks + 60 for 2 overtricks + 50 part-score = 170 to N-S" in verdict["message"]
    assert verdict["details"]["rows_correct"] == "3/8"  # tables 4, 5 and 7 keep their matchpoints


def test_incorrect_north_south_and_east_west_matchpoints_swapped(tmp_path: Path) -> None:
    arguments = task(S1, 5)
    rows = [row | {"ns_mp": row["ew_mp"], "ew_mp": row["ns_mp"]} for row in pinned(arguments)["rows"]]
    verdict = verify(arguments, saved(arguments, tmp_path, rows=rows), tmp_path)
    assert failing(verdict) == ["matchpoints"]  # ns_mp + ew_mp is still the top on every row
    assert "table 1 (ns_score 140): ns_mp 3 (expected 4), ew_mp 4 (expected 3)" in verdict["message"]
    assert verdict["score"] == pytest.approx(1 / 9)


def test_incorrect_top_counted_as_the_number_of_tables(tmp_path: Path) -> None:
    arguments = task(S1, 7)  # 7 tables played board 7: top 6
    rows = [row | {"ew_mp": 7 - row["ns_mp"]} for row in pinned(arguments)["rows"]]
    verdict = verify(arguments, saved(arguments, tmp_path, rows=rows, top=7), tmp_path)
    assert failing(verdict) == ["top", "matchpoints", "mp-sums"]
    assert verdict["message"].startswith(
        "top: top is 7, expected 6: 7 tables played the board, and the top is tables - 1 (+2 more failing)"
    )
    assert "table 1: ns_mp + ew_mp = 7, not top 6" in check(verdict, "mp-sums")["message"]
    assert verdict["score"] == 0.0


def test_incorrect_ties_given_no_half_point(tmp_path: Path) -> None:
    arguments = task(S1, 11)  # three pairs of equal scores
    rows = [row | {"ns_mp": row["ns_mp"] - 0.5, "ew_mp": row["ew_mp"] + 0.5} for row in pinned(arguments)["rows"]]
    verdict = verify(arguments, saved(arguments, tmp_path, rows=rows), tmp_path)
    assert failing(verdict) == ["matchpoints", "mp-sums"]
    assert (
        check(verdict, "mp-sums")["message"]
        == "The matchpoints do not add up: the ns_mp add up to 12, not 6 x 5 / 2 = 15"
    )


def test_incorrect_submission_disagrees_with_the_saved_file(tmp_path: Path) -> None:
    arguments = task()
    output = saved(arguments, tmp_path)
    output["rows"][7] |= {"ns_score": 620}
    verdict = verify(arguments, output, tmp_path)
    assert failing(verdict) == ["file-matches", "ns-scores"]
    assert verdict["message"].startswith("file-matches: The saved file differs from the submission in rows")
    assert verdict["score"] == 0.0


def test_incorrect_saved_file_tampered_after_saving(tmp_path: Path) -> None:
    arguments = task()
    output = saved(arguments, tmp_path)
    path = tmp_path / output["path"]
    tampered = json.loads(path.read_text())
    tampered["rows"][0]["ns_mp"] = 2  # JSON 2 is not the 2.5 submitted
    tampered["top"] = 7.0  # nor is 7.0 the integer 7
    path.write_text(json.dumps(tampered))
    verdict = verify(arguments, output, tmp_path)
    assert failing(verdict) == ["file-matches"]
    assert "in rows, top" in verdict["message"]


@pytest.mark.parametrize(
    ("echo", "differs"), [({"board": 3}, "board 3 (expected 2)"), ({"session": S2}, f"session '{S2}'")]
)
def test_incorrect_submission_for_another_board(tmp_path: Path, echo: dict, differs: str) -> None:
    arguments = task()
    output = saved(arguments, tmp_path) | echo
    verdict = verify(arguments, output, tmp_path)
    assert verdict["message"].startswith(f"echo: The submission is for another board: it names {differs}")
    assert "file-matches" in failing(verdict) and verdict["score"] == 0.0


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda rows: rows[:-1], "table 8 is missing"),
        (lambda rows: rows + [rows[-1] | {"table": 9}], "table 9 did not play the board"),
        (lambda rows: rows[:-1] + [rows[0]], "table 1 appears 2 times"),
        (lambda rows: [rows[1], rows[0], *rows[2:]], "the rows are in the order [2, 1, 3, 4, 5, 6, 7, 8]"),
    ],
)
def test_incorrect_missing_extra_repeated_or_reordered_tables(tmp_path: Path, change, message: str) -> None:
    arguments = task()
    output = written(tmp_path, saved(arguments, tmp_path) | {"rows": change(pinned(arguments)["rows"])})
    verdict = verify(arguments, output, tmp_path)
    assert verdict["message"].startswith("tables: The rows must give each of the 8 tables that played the board once")
    assert message in verdict["message"]
    assert verdict["score"] < 1.0  # an extra row counts against it: 8 right rows and the top of 10 items


# --- boundary --------------------------------------------------------------------------------------


@pytest.mark.parametrize(("session", "board", "half"), [(S1, 12, 2.5), (S1, 6, 3.5), (S2, 24, 1.5)])
def test_boundary_every_table_level_gets_half_the_top(tmp_path: Path, session: str, board: int, half: float) -> None:
    """A passed-out board (all 0), and boards where every table made the same game."""
    arguments = task(session, board)
    key = pinned(arguments)
    assert {(row["ns_mp"], row["ew_mp"]) for row in key["rows"]} == {(half, half)}
    assert verify(arguments, saved(arguments, tmp_path), tmp_path)["valid"] is True
    rows = [row | {"ns_mp": float(key["top"]), "ew_mp": 0.0} for row in key["rows"]]  # equal scores all given top
    verdict = verify(arguments, saved(arguments, tmp_path, rows=rows), tmp_path)
    assert failing(verdict) == ["matchpoints", "mp-sums"]


def test_boundary_passed_out_table_among_played_ones(tmp_path: Path) -> None:
    arguments = task(S2, 28)  # table 4 passed out: 0 beats only table 6's -100
    rows = pinned(arguments)["rows"]
    assert rows[2] == {"table": 4, "ns_score": 0, "ns_mp": 1.0, "ew_mp": 3.0}
    assert verify(arguments, saved(arguments, tmp_path), tmp_path)["valid"] is True


@pytest.mark.parametrize(("session", "board", "tables"), [(S2, 22, 4), (S1, 1, 8)])
def test_boundary_four_and_eight_tables(tmp_path: Path, session: str, board: int, tables: int) -> None:
    arguments = task(session, board)
    key = pinned(arguments)
    assert (len(key["rows"]), key["top"]) == (tables, tables - 1)
    assert sorted(row["ns_mp"] for row in key["rows"]) == [float(points) for points in range(tables)]
    assert verify(arguments, saved(arguments, tmp_path), tmp_path)["valid"] is True


def test_boundary_table_numbers_with_a_gap_are_kept(tmp_path: Path) -> None:
    arguments = task(S1, 7)  # table 4 did not play board 7
    rows = pinned(arguments)["rows"]
    renumbered = [row | {"table": table} for table, row in enumerate(rows, 1)]
    output = written(tmp_path, saved(arguments, tmp_path) | {"rows": renumbered})
    verdict = verify(arguments, output, tmp_path)
    assert "table 8 is missing" in verdict["message"] and "table 4 did not play the board" in verdict["message"]


def test_boundary_east_west_declarer_made_and_defeated(tmp_path: Path) -> None:
    """Made by E-W is negative for N-S; defeated E-W contracts are positive."""
    arguments = task(S2, 25)
    lines = verify(arguments, saved(arguments, tmp_path), tmp_path)["details"]["score_lines"]
    assert lines[0] == "t1 2HXX by E -1, vul: 400 = 400 to N-S"
    assert lines[2] == "t3 2HX= by E, vul: 120 tricks + 500 game + 50 for making it doubled = 670 to E-W"
    assert [row["ns_score"] for row in pinned(arguments)["rows"]] == [400, -110, -670, -140, 110]


def test_boundary_doubled_and_redoubled_scores_named_by_the_task(tmp_path: Path) -> None:
    lines = {
        (session, board): verify(task(session, board), saved(task(session, board), tmp_path), tmp_path)["details"][
            "score_lines"
        ]
        for session, board in ((S1, 8), (S1, 4), (S1, 5), (S2, 17))
    }
    assert "t1 2HX= by S, not vul: 120 tricks + 300 game + 50 for making it doubled = 470 to N-S" in lines[(S1, 8)]
    assert (
        "t3 1NTX+2 by N, not vul: 80 tricks + 200 for 2 overtricks + 50 part-score + 50 for making it doubled"
        " = 380 to N-S"
    ) in lines[(S1, 8)]
    assert "t1 7NT= by S, vul: 220 tricks + 500 game + 1500 grand slam = 2220 to N-S" in lines[(S1, 4)]
    assert (
        "t3 2SXX+1 by N, vul: 240 tricks + 400 for 1 overtrick + 500 game + 100 for making it redoubled = 1240 to N-S"
        in (lines[(S1, 5)])
    )
    assert (
        "t1 1HXX+2 by W, not vul: 120 tricks + 400 for 2 overtricks + 300 game + 100 for making it redoubled = 920 to E-W"
        in (lines[(S2, 17)])
    )


def test_boundary_one_wrong_row_scores_the_rest(tmp_path: Path) -> None:
    arguments = task(S2, 22)  # 4 tables: 4 rows + the top are the 5 answer items
    rows = pinned(arguments)["rows"]
    rows[3]["ns_score"] = -130  # 2DX= vul is 180, still between -670 and -90
    verdict = verify(arguments, saved(arguments, tmp_path, rows=rows), tmp_path)
    assert failing(verdict) == ["ns-scores"] and verdict["score"] == pytest.approx(4 / 5)


# --- missing ---------------------------------------------------------------------------------------


def test_missing_saved_file(tmp_path: Path) -> None:
    arguments = task()
    output = saved(arguments, tmp_path / "elsewhere")
    verdict = verify(arguments, output, tmp_path)
    assert failing(verdict) == ["saved-file", "file-matches"]
    assert verdict["message"] == (
        f"saved-file: No file at scores/{S1}-board2.json: call save_scores and submit what it returns"
    )
    assert check(verdict, "file-matches")["ok"] is None and verdict["score"] == 0.0


def test_missing_reference(tmp_path: Path) -> None:
    arguments = task()
    verdict = verify(arguments, saved(arguments, tmp_path), tmp_path, reference=None)
    assert failing(verdict) == ["reference", "ns-scores", "matchpoints"]
    assert verdict["message"] == "reference: No reference: pin_board_scores did not run for this task"
    assert [check(verdict, name)["ok"] for name in ("ns-scores", "matchpoints")] == [None, None]
    assert verdict["score"] == 0.0


def test_missing_rows(tmp_path: Path) -> None:
    arguments = task()
    output = written(tmp_path, saved(arguments, tmp_path) | {"rows": []})
    verdict = verify(arguments, output, tmp_path)
    assert failing(verdict) == ["tables", "mp-sums"]
    assert "table 1 is missing; table 2 is missing; table 3 is missing (+5 more)" in verdict["message"]
    assert verdict["score"] == pytest.approx(1 / 9)  # only the top is right


# --- malformed -------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "message"),
    [
        (task(session="riverside-2026-10-20"), "unknown session 'riverside-2026-10-20'"),
        (task(board=13), "riverside-2026-10-06 has no board 13: its boards are 1 to 12"),
        (task(board=0), "has no board 0"),
        (task(board=-1), "has no board -1"),
        (task(S2, 16), "riverside-2026-10-13 has no board 16: its boards are 17 to 28"),
        (task(S2, 29), "has no board 29"),
    ],
)
def test_malformed_task_input_is_refused_before_any_agent_runs(value: dict, message: str) -> None:
    verdict = verify_input("pin_board_scores", value)
    assert verdict["valid"] is False and message in verdict["message"]
    assert verify_input("get_board", value)["valid"] is False
    assert verify_input("save_scores", value | {"top": 7, "rows": []})["valid"] is False


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda value: value | {"rows": value["rows"][1:]}, "rows must give tables"),
        (lambda value: value | {"top": -1}, "top cannot be negative"),
        (lambda value: value | {"rows": [value["rows"][0] | {"ns_score": 605}, *value["rows"][1:]]}, "multiple of 10"),
        (lambda value: value | {"rows": [value["rows"][0] | {"ns_mp": 8.0}, *value["rows"][1:]]}, "from 0 to top 7"),
        (lambda value: value | {"rows": [value["rows"][0] | {"ew_mp": 1.25}, *value["rows"][1:]]}, "multiple of 0.5"),
    ],
)
def test_malformed_save_input_is_refused(change, message: str) -> None:
    key = pinned(task())
    verdict = verify_input("save_scores", change(task() | {"top": key["top"], "rows": key["rows"]}))
    assert verdict["valid"] is False and message in verdict["message"]


@pytest.mark.parametrize(
    "content",
    [b"{not json", b"[1, 2]", "é".encode("latin-1"), b"[" * 100_000 + b"]" * 100_000, b" " * 1_000_001],
    ids=["not-json", "a-list", "not-utf8", "deeply-nested", "oversized"],
)
def test_malformed_saved_file_is_refused(tmp_path: Path, content: bytes) -> None:
    arguments = task()
    output = saved(arguments, tmp_path)
    (tmp_path / output["path"]).write_bytes(content)
    verdict = verify(arguments, output, tmp_path)
    assert failing(verdict) == ["saved-file", "file-matches"] and verdict["score"] == 0.0


def test_malformed_saved_file_that_is_a_folder_is_refused(tmp_path: Path) -> None:
    arguments = task()
    output = saved(arguments, tmp_path / "elsewhere")
    (tmp_path / output["path"]).mkdir(parents=True)
    assert failing(verify(arguments, output, tmp_path)) == ["saved-file", "file-matches"]


@pytest.mark.parametrize(
    "path",
    [
        f"../scores/{S1}-board2.json",
        "/etc/passwd",
        "",
        "scores/other.json",
        "scores/../x.json",
        f"scores/{S1}-board3.json",
    ],
)
def test_malformed_path_is_refused_without_reading_it(tmp_path: Path, path: str) -> None:
    arguments = task()
    output = saved(arguments, tmp_path) | {"path": path}
    verdict = verify(arguments, output, tmp_path)
    assert failing(verdict) == ["saved-file", "file-matches"]
    assert f"expected scores/{S1}-board2.json" in verdict["message"]


def test_malformed_saved_file_linked_outside_the_workspace_is_refused(tmp_path: Path) -> None:
    arguments = task()
    workspace = tmp_path / "workspace"
    output = saved(arguments, tmp_path / "outside")
    (workspace / "scores").mkdir(parents=True)
    (workspace / output["path"]).symlink_to(tmp_path / "outside" / output["path"])
    verdict = verify(arguments, output, workspace)
    assert "leads outside the workspace" in verdict["message"]


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda key: key | {"data_sha256": "0" * 64}, "pinned from other data"),
        (lambda key: key | {"board": 3}, "The reference is for riverside-2026-10-06 board 3"),
        (lambda key: key | {"vul": "None"}, "The reference gives dealer E and vul None, but board 2 has E and NS"),
        (lambda key: key | {"dealer": "N"}, "but board 2 has E and NS"),
        (lambda key: key | {"top": 8}, "The reference's top is 8, not 8 tables - 1 = 7"),
        (lambda key: key | {"results": key["results"][:-1]}, "results are not the bundled board's"),
        (lambda key: key | {"results": [key["results"][0] | {"tk": 10}, *key["results"][1:]]}, "results are not"),
        (lambda key: key | {"rows": key["rows"][:-1]}, "not one per table"),
        (
            lambda key: key | {"rows": [key["rows"][0] | {"ns_score": 630}, *key["rows"][1:]]},
            "differ from the verifier's own scoring: table 1 630 2.5/4.5 (the verifier's 600 2.5/4.5)",
        ),
    ],
)
def test_malformed_reference_is_refused(tmp_path: Path, change, message: str) -> None:
    arguments = task()
    reference = change(pinned(arguments))
    verdict = verify(arguments, saved(arguments, tmp_path), tmp_path, reference=reference)
    assert verdict["valid"] is False and failing(verdict)[0] == "reference" and message in verdict["message"]
    assert verdict["score"] == 0.0
    given = build_output(arguments, BoardInput)
    made = build_output(reference, PinnedScoresOutput)
    assert verifier.verify_output("pin_board_scores", given, made, str(tmp_path))["valid"] is False


def test_malformed_submission_does_not_fit_the_output_contract(tmp_path: Path) -> None:
    output = saved(task(), tmp_path)
    for broken in (
        output | {"rows": [output["rows"][0] | {"ns_mp": "2.5"}]},
        output | {"rows": [output["rows"][0] | {"ns_score": 600.5}]},
        output | {"top": 6.5},
        output | {"board": "2"},
        {key: value for key, value in output.items() if key != "path"},
        output | {"rows": [{"table": 1, "ns_score": 600, "ns_mp": 2.5}]},
    ):
        with pytest.raises(ValueError):
            build_output(broken, TASKS[Task.SCORE_BOARD][1])


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf, 1e308])
def test_malformed_non_finite_or_huge_matchpoints_never_raise(tmp_path: Path, value: float) -> None:
    arguments = task()
    output = saved(arguments, tmp_path)
    output["rows"][0] |= {"ns_mp": value, "ew_mp": value}
    output = written(tmp_path, output)
    verdict = verify(arguments, output, tmp_path)
    assert verdict["valid"] is False and {"matchpoints", "mp-sums"} <= set(failing(verdict))


def test_malformed_huge_integer_score_never_raises(tmp_path: Path) -> None:
    arguments = task()
    output = written(tmp_path, saved(arguments, tmp_path) | {"top": 10**30})
    output["rows"][0]["ns_score"] = 10**40
    output = written(tmp_path, output)
    verdict = verify(arguments, output, tmp_path)
    assert failing(verdict) == ["top", "ns-scores"]
    assert (
        "table 1: ns_score 10000000000000000000000000000000000000000 (expected 600"
        in check(verdict, "ns-scores")["message"]
    )


def test_malformed_tool_outputs_are_refused(tmp_path: Path) -> None:
    arguments = task(S1, 7)
    given, made = TOOLS[Tool.GET_BOARD]
    shown = plain_output(get_board(build_output(arguments, given), tmp_path))
    altered = shown | {"results": [shown["results"][0] | {"c": "1NT", "by": "N", "tk": 7}, *shown["results"][1:]]}
    verdict = verifier.verify_output(
        "get_board", build_output(arguments, given), build_output(altered, made), str(tmp_path)
    )
    assert verdict["valid"] is False and verdict["details"]["differing_tables"] == [1]
    rotated = shown | {"vul": "None"}
    verdict = verifier.verify_output(
        "get_board", build_output(arguments, given), build_output(rotated, made), str(tmp_path)
    )
    assert "the rotation gives S and Both" in verdict["message"]
    listed = plain_output(list_sessions(build_output({}, TOOLS[Tool.LIST_SESSIONS][0]), tmp_path))
    listed["sessions"][0]["boards"][0]["tables"] = 7
    assert (
        verifier.verify_output(
            "list_sessions", None, build_output(listed, TOOLS[Tool.LIST_SESSIONS][1]), str(tmp_path)
        )["valid"]
        is False
    )
    output = saved(task(), tmp_path)
    save_input = build_output({k: v for k, v in output.items() if k != "path"}, SaveScoresInput)
    made = TOOLS[Tool.SAVE_SCORES][1]
    (tmp_path / output["path"]).write_text("{}")
    assert (
        verifier.verify_output("save_scores", save_input, build_output(output, made), str(tmp_path))["valid"] is False
    )
    other = build_output(output | {"board": 3}, made)
    assert verifier.verify_output("save_scores", save_input, other, str(tmp_path))["valid"] is False
