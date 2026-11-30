from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from answers import MUTANTS, answer, materially_different
from slimconfig import build_output, plain_output

import verifier
from contract import CASES, TASKS, TOOLS, Battle, BattlesOutput, LeaderboardOutput, Task, Tool
from plugin import cases

TASK = Task.RANK_ARENA.value


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_task(case: int, output: dict, reference: BattlesOutput | None, workspace: Path) -> dict:
    given, made = TASKS[Task.RANK_ARENA]
    pinned = None if reference is None else build_output(plain_output(reference), BattlesOutput)
    return verifier.verify_task(
        TASK, build_output({"case": case}, given), build_output(output, made), pinned, str(workspace)
    )


def verify_input(tool: Tool, value: dict) -> dict:
    return verifier.verify_input(tool.value, build_output(value, TOOLS[tool][0]))


def verify_output(tool: Tool, given: dict, made: dict) -> dict:
    given_class, made_class = TOOLS[tool]
    return verifier.verify_output(tool.value, build_output(given, given_class), build_output(made, made_class), ".")


@pytest.mark.parametrize("number", range(1, CASES + 1))
def test_approves_the_right_leaderboard_of_every_case(number: int, tmp_path: Path) -> None:
    record = cases.battle_record(number)
    verdict = verify_task(number, answer(record), record, tmp_path)
    assert verdict["valid"] is True and verdict["score"] == 1.0, verdict["message"]


@pytest.mark.parametrize("number", range(1, CASES + 1))
@pytest.mark.parametrize("mutant", sorted(MUTANTS))
def test_refuses_a_wrong_leaderboard_exactly_when_it_differs(number: int, mutant: str, tmp_path: Path) -> None:
    record = cases.battle_record(number)
    wrong = answer(record, **MUTANTS[mutant])
    verdict = verify_task(number, wrong, record, tmp_path)
    if materially_different(wrong, answer(record)):
        assert verdict["valid"] is False and verdict["score"] < 1.0, f"{mutant} was approved"
    else:
        assert verdict["valid"] is True, f"{mutant} gives the right leaderboard here, yet: {verdict['message']}"


@pytest.mark.parametrize("mutant", sorted(MUTANTS))
def test_every_wrong_way_shows_in_some_case(mutant: str) -> None:
    records = [cases.battle_record(number) for number in range(1, CASES + 1)]
    assert any(materially_different(answer(record, **MUTANTS[mutant]), answer(record)) for record in records)


def test_each_wrong_leaderboard_says_what_is_wrong(tmp_path: Path) -> None:
    def message(number: int, mutant: str) -> str:
        record = cases.battle_record(number)
        return verify_task(number, answer(record, **MUTANTS[mutant]), record, tmp_path)["message"]

    assert message(5, "equal ratings in reverse name order").startswith("row 1 (aurora-7b): model is 'dune-8x7b'")
    assert message(6, "K factor of 32 whatever the case says").startswith("row 1 (cedar-70b): rating is")
    assert message(3, "skipped records not listed").startswith("skipped [], expected ['j02'")
    assert message(1, "last row missing") == "3 rows submitted, expected 4"
    assert "rating is 1033.33, expected 1033.334158" in message(1, "ratings rounded to 2 decimals")


def test_a_rating_within_the_tolerance_passes_and_one_beyond_fails(tmp_path: Path) -> None:
    record = cases.battle_record(6)
    right = answer(record)
    for shift, valid in ((5e-7, True), (5e-6, False)):
        rows = [dict(row) for row in right["leaderboard"]]
        rows[3]["rating"] += shift
        assert verify_task(6, {**right, "leaderboard": rows}, record, tmp_path)["valid"] is valid


def test_scores_the_share_of_right_rows_and_the_skipped_list(tmp_path: Path) -> None:
    record = cases.battle_record(3)
    right = answer(record)
    assert verify_task(3, {**right, "skipped": []}, record, tmp_path)["score"] == 4 / 5
    rows = [dict(row) for row in right["leaderboard"]]
    rows[0]["wins"] += 1
    assert verify_task(3, {**right, "leaderboard": rows}, record, tmp_path)["score"] == 4 / 5
    assert verify_task(3, {"leaderboard": [], "skipped": []}, record, tmp_path)["score"] == 0.0


def test_refuses_without_the_reference_of_the_case_asked_for(tmp_path: Path) -> None:
    record = cases.battle_record(1)
    assert verify_task(1, answer(record), None, tmp_path)["valid"] is False
    assert verify_task(4, answer(record), record, tmp_path)["valid"] is False


def test_a_log_with_no_valid_battle_has_an_empty_leaderboard(tmp_path: Path) -> None:
    junk = [Battle("x1", "aurora-7b", "aurora-7b", "model_a"), Battle("x2", "aurora-7b", "basil-13b", "draw")]
    record = replace(cases.battle_record(1), battles=junk)
    assert verify_task(1, {"leaderboard": [], "skipped": ["x1", "x2"]}, record, tmp_path)["valid"] is True
    row = {"rank": 1, "model": "aurora-7b", "rating": 1000.0, "wins": 0, "losses": 0, "ties": 0, "battles": 0}
    assert verify_task(1, {"leaderboard": [row], "skipped": ["x1", "x2"]}, record, tmp_path)["valid"] is False


def test_a_battle_id_after_a_skipped_record_of_that_id_is_skipped_too(tmp_path: Path) -> None:
    log = [Battle("x1", "aurora-7b", "aurora-7b", "model_a"), Battle("x1", "aurora-7b", "basil-13b", "model_a")]
    record = replace(cases.battle_record(1), battles=log)
    assert verify_task(1, {"leaderboard": [], "skipped": ["x1", "x1"]}, record, tmp_path)["valid"] is True


@pytest.mark.parametrize(
    "output",
    [
        {"leaderboard": []},
        {"leaderboard": [{"rank": 1, "model": "a", "rating": "1016.0", "wins": 1, "losses": 0, "ties": 0,
                          "battles": 1}], "skipped": []},
        {"leaderboard": [{"rank": 1.5, "model": "a", "rating": 1016.0, "wins": 1, "losses": 0, "ties": 0,
                          "battles": 1}], "skipped": []},
        {"leaderboard": [{"rank": 1, "model": "a", "rating": 1016.0}], "skipped": []},
        {"leaderboard": {"a": 1016.0}, "skipped": []},
        {"leaderboard": [], "skipped": [], "k_factor": 32},
    ],
)
def test_the_contract_refuses_a_malformed_output_before_the_verifier(output: dict) -> None:
    with pytest.raises(ValueError):
        build_output(output, LeaderboardOutput)


def test_checks_what_the_types_cannot_say() -> None:
    assert verify_input(Tool.READ_BATTLES, {"case": 1})["valid"] is True
    assert verify_input(Tool.READ_BATTLES, {"case": 0})["valid"] is False
    assert verify_input(Tool.BATTLE_RECORD, {"case": CASES + 1})["valid"] is False
    battle = {"rating_a": 1000.0, "rating_b": 1016.0, "outcome": "tie", "k_factor": 32.0}
    assert verify_input(Tool.APPLY_BATTLE, battle)["valid"] is True
    assert verify_input(Tool.APPLY_BATTLE, {**battle, "k_factor": 0.0})["valid"] is False
    assert verify_input(Tool.APPLY_BATTLE, {**battle, "k_factor": -32.0})["valid"] is False
    assert verify_input(Tool.APPLY_BATTLE, {**battle, "rating_a": float("nan")})["valid"] is False


def test_checks_each_update() -> None:
    given = {"rating_a": 1000.0, "rating_b": 1000.0, "outcome": "a_wins", "k_factor": 32.0}
    right = {"expected_a": 0.5, "new_rating_a": 1016.0, "new_rating_b": 984.0}
    assert verify_output(Tool.APPLY_BATTLE, given, right)["valid"] is True
    assert verify_output(Tool.APPLY_BATTLE, given, {**right, "new_rating_a": 1016.01})["valid"] is False
    assert verify_output(Tool.APPLY_BATTLE, given, {**right, "expected_a": 0.6})["valid"] is False
    swapped = {**right, "new_rating_a": 984.0, "new_rating_b": 1016.0}
    assert verify_output(Tool.APPLY_BATTLE, given, swapped)["valid"] is False


def test_checks_the_logs() -> None:
    for number in range(1, CASES + 1):
        record = plain_output(cases.battle_record(number))
        assert verify_output(Tool.READ_BATTLES, {"case": number}, record)["valid"] is True
        assert verify_output(Tool.BATTLE_RECORD, {"case": number}, record)["valid"] is True
    record = plain_output(cases.battle_record(1))
    assert verify_output(Tool.READ_BATTLES, {"case": 2}, record)["valid"] is False
    assert verify_output(Tool.READ_BATTLES, {"case": 1}, {**record, "battles": []})["valid"] is False
    assert verify_output(Tool.READ_BATTLES, {"case": 1}, {**record, "k_factor": 0.0})["valid"] is False
