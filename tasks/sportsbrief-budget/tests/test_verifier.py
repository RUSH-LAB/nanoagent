"""The pack-briefing verdict: a gold run holds every constraint on every budget, any best selection passes,
and each of the 8 constraints fails on its own case with its own message; plus the per-call checks."""

from __future__ import annotations

import copy
import itertools
import json
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import BudgetInput, PackingOutput, PinPackingOutput, SnippetsInput, SnippetsOutput
from plugin import rules
from plugin.budget import expected_output, list_snippets, pin_packing, receipt_path
from verifier.task import TEXT


class Run:
    """A pack-briefing run: the answer key pinned, list_snippets called in the workspace (its receipt
    written), and one correct submission ready to be judged or broken."""

    def __init__(self, workspace: Path, briefing: str = "morning-brief", budget: int = 60, read: bool = True) -> None:
        self.workspace = workspace
        self.task = {"briefing": briefing, "budget_tokens": budget}
        self.given = build_output(self.task, BudgetInput)
        self.pin = plain_output(pin_packing(self.given, workspace / "scratch"))
        if read:
            self.listed = plain_output(list_snippets(build_output({"briefing": briefing}, SnippetsInput), workspace))
        self.gold = plain_output(expected_output(self.given))
        self.snippets = {snippet["id"]: snippet for snippet in self.pin["snippets"]}

    def verdict(self, submission: dict | None = None, pin: dict | None = None, reference: bool = True) -> dict:
        submission = self.gold if submission is None else submission
        pinned = None if not reference else build_output(self.pin if pin is None else pin, PinPackingOutput)
        return verifier.verify_task("pack-briefing", self.given, build_output(submission, PackingOutput), pinned, str(self.workspace))

    def selection(self, ids: list[str], **changes) -> dict:
        totals = {
            "total_tokens": sum(self.snippets[name]["tokens"] for name in ids),
            "total_importance": sum(self.snippets[name]["importance"] for name in ids),
        }
        return {**self.gold, "selected": ids, **totals, **changes}


def failed(found: dict) -> list[str]:
    return [check["id"] for check in found["details"]["constraints"] if check["ok"] is False]


def unchecked(found: dict) -> list[str]:
    return [check["id"] for check in found["details"]["constraints"] if check["ok"] is None]


@pytest.mark.parametrize("briefing", ["morning-brief", "late-night", "weekend"])
@pytest.mark.parametrize("budget", [0, 8, 20, 45, 60, 80, 100, 10000])
def test_a_gold_run_holds_every_constraint(tmp_path: Path, briefing: str, budget: int) -> None:
    run = Run(tmp_path, briefing, budget)
    found = run.verdict()
    assert found["valid"], found["message"]
    assert found["score"] == 1.0 and found["message"].startswith("All 8 checks hold")
    assert [check["ok"] for check in found["details"]["constraints"]] == [True] * 8
    assert [check["id"] for check in found["details"]["constraints"]] == list(TEXT)
    assert found["details"]["expected"]["best_importance"] == found["details"]["reached"] == found["details"]["best"]
    assert len(json.dumps(found)) < 4000, "the verdict lands in the chat's context: keep it small"


def test_every_best_selection_passes_not_only_the_pinned_one(tmp_path: Path) -> None:
    run = Run(tmp_path, "late-night", 45)
    assert run.gold["selected"] == ["s02", "s08"]
    other = run.verdict(run.selection(["s03", "s08"]))
    assert other["valid"] and other["score"] == 1.0
    by_id = run.snippets
    best = run.pin["best_importance"]
    alternatives = [
        list(chosen)
        for size in range(len(by_id) + 1)
        for chosen in itertools.combinations(sorted(by_id), size)
        if sum(by_id[name]["tokens"] for name in chosen) <= 45 and sum(by_id[name]["importance"] for name in chosen) == best
    ]
    assert len(alternatives) == 2 and all(run.verdict(run.selection(chosen))["valid"] for chosen in alternatives)


def test_no_answer_key_fails_first_and_scores_zero(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict(reference=False)
    assert not found["valid"] and found["score"] == 0.0
    assert failed(found) == ["answer-key"] and "pin_packing was not run" in found["message"]
    assert unchecked(found) == list(TEXT)[1:]


def test_an_answer_key_for_another_budget_fails_answer_key(tmp_path: Path) -> None:
    run = Run(tmp_path)
    other = plain_output(pin_packing(build_output({**run.task, "budget_tokens": 80}, BudgetInput), tmp_path / "other"))
    found = run.verdict(pin=other)
    assert failed(found) == ["answer-key"] and found["score"] == 0.0 and "another task" in found["message"]


def test_a_tampered_answer_key_fails_answer_key_data(tmp_path: Path) -> None:
    run = Run(tmp_path)
    pin = copy.deepcopy(run.pin)
    pin["snippets"][0]["text"] += " extra"
    pin["snippets"][0]["tokens"] += 1
    found = run.verdict(pin=pin)
    assert failed(found) == ["answer-key-data"] and found["score"] == 0.0
    assert "The pinned snippets are not the bundled morning-brief: the snippets are not the bundled briefing morning-brief: sha256" in found["message"]
    assert unchecked(found) == list(TEXT)[2:]
    pin = copy.deepcopy(run.pin)
    pin["best_importance"] += 1
    assert "not what the rules give" in run.verdict(pin=pin)["message"]


def test_a_submission_for_another_budget_fails_task_echo(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict({**run.gold, "budget_tokens": 61})
    assert failed(found) == ["task-echo"] and found["score"] == 0.0
    assert "task-echo: The submission is for {'briefing': 'morning-brief', 'budget_tokens': 61}, not the task" in found["message"]


def test_submitting_without_calling_list_snippets_fails_agent_read(tmp_path: Path) -> None:
    run = Run(tmp_path, read=False)
    found = run.verdict()
    assert failed(found) == ["agent-read"] and found["score"] == 0.0
    assert "agent-read: No readable receipt at budget/morning-brief.json: list_snippets was not called" in found["message"]
    assert [check["ok"] for check in found["details"]["constraints"]][4:] == [True] * 4, "the selection itself is still judged"
    list_snippets(build_output({"briefing": "weekend"}, SnippetsInput), tmp_path)
    assert failed(run.verdict()) == ["agent-read"], "a receipt for another briefing does not count"


def test_a_receipt_altered_after_list_snippets_fails_agent_read(tmp_path: Path) -> None:
    run = Run(tmp_path)
    path = receipt_path(tmp_path, "morning-brief")
    receipt = json.loads(path.read_text())
    receipt["snippets"][1]["importance"] = 10
    path.write_text(json.dumps(receipt))
    found = run.verdict()
    assert failed(found) == ["agent-read"] and "was altered after list_snippets" in found["message"]
    path.write_text("{")
    assert "No readable receipt" in run.verdict()["message"]
    path.write_text("[" * 50000 + "]" * 50000)  # nested past the decoder's depth: not JSON the verifier can read
    assert "No readable receipt" in run.verdict()["message"]
    path.write_text(json.dumps({"briefing": "morning-brief"}))
    assert "does not hold exactly briefing, briefing_sha256, snippets and written_at" in run.verdict()["message"]


def test_a_receipt_left_by_an_earlier_run_fails_agent_read(tmp_path: Path) -> None:
    run = Run(tmp_path)
    path = receipt_path(tmp_path, "morning-brief")
    receipt = json.loads(path.read_text())
    receipt["written_at"] = "2026-10-01T00:00:00Z"  # before this task's answer key was pinned
    path.write_text(json.dumps(receipt))
    found = run.verdict()
    assert failed(found) == ["agent-read"] and found["score"] == 0.0
    assert "was written at 2026-10-01T00:00:00Z, before the answer key was pinned at" in found["message"] and "Call list_snippets in this run." in found["message"]
    receipt["written_at"] = "yesterday"
    path.write_text(json.dumps(receipt))
    assert "the receipt's written_at is not a UTC time" in run.verdict()["message"]
    pin = copy.deepcopy(run.pin)
    pin["pinned_at"] = "2026-10-01T25:00:00Z"
    found = run.verdict(pin=pin)
    assert failed(found) == ["answer-key-data"] and "The pinned time is not a UTC time" in found["message"]


def test_a_malformed_selection_fails_well_formed_and_stops_the_judgement(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict({**run.gold, "selected": [*run.gold["selected"], "s99"]})
    assert failed(found) == ["well-formed"] and found["score"] == 0.0
    assert "well-formed: The selection is malformed: s99 is not in the briefing (ids are s01, s02, ...)." == found["message"]
    assert unchecked(found) == list(TEXT)[5:]
    found = run.verdict({**run.gold, "selected": ["s02", "s02", "s03"]})
    assert "s02 is selected more than once" in found["message"]
    found = run.verdict({**run.gold, "selected": ["s09", "s02", "s03"]})
    assert "the ids are not in id order" in found["message"]


def test_a_selection_over_the_budget_fails_within_budget_and_scores_zero(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict(run.selection(["s01", "s02", "s09"]))
    assert failed(found) == ["within-budget"] and found["score"] == 0.0
    assert "within-budget: The selected snippets hold 71 tokens, 11 over the budget of 60." == found["message"]
    assert unchecked(found) == ["optimal"]
    empty = Run(tmp_path / "zero", "weekend", 0)
    found = empty.verdict(empty.selection(["s09"]))
    assert failed(found) == ["within-budget"] and "7 tokens, 7 over the budget of 0" in found["message"]


def test_wrong_totals_fail_totals_consistent(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict({**run.gold, "total_tokens": 60, "total_importance": 23})
    assert failed(found) == ["totals-consistent"] and found["score"] == 0.99
    assert "totals-consistent: The submission says 60 tokens and importance 23, but the selected snippets add up to 59 tokens and importance 22." == found["message"]


def test_a_greedy_selection_fails_optimal_and_names_a_best_one(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict(run.selection(["s01", "s09"]))  # the two most important snippets
    assert failed(found) == ["optimal"] and found["score"] == pytest.approx(18 / 22)
    assert "optimal: The selection reaches importance 18, but s02, s03, s09 reaches 22 in 59 tokens." == found["message"]
    found = run.verdict(run.selection([]))
    assert failed(found) == ["optimal"] and found["score"] == 0.0 and found["details"]["reached"] == 0


def test_every_constraint_entry_has_the_same_keys_and_is_json(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict(run.selection(["s01", "s02", "s03", "s09"], total_importance=99))
    assert not found["valid"]
    for check in found["details"]["constraints"]:
        assert list(check) == ["id", "constraint", "ok", "expected", "actual", "message"]
        assert check["ok"] in (True, False, None)
    json.dumps(found)


# Every tool call is checked too.
def test_verify_input_refuses_a_budget_out_of_range() -> None:
    assert verifier.verify_input("pin_packing", build_output({"briefing": "weekend", "budget_tokens": -1}, BudgetInput))["valid"] is False
    assert verifier.verify_input("pin_packing", build_output({"briefing": "weekend", "budget_tokens": 10001}, BudgetInput))["valid"] is False
    assert verifier.verify_input("pin_packing", build_output({"briefing": "weekend", "budget_tokens": 0}, BudgetInput))["valid"] is True
    assert verifier.verify_input("list_snippets", build_output({"briefing": "weekend"}, SnippetsInput))["valid"] is True


def test_verify_output_holds_each_tool_to_the_rules(tmp_path: Path) -> None:
    given = build_output({"briefing": "late-night"}, SnippetsInput)
    listed = build_output(plain_output(list_snippets(given, tmp_path)), SnippetsOutput)
    assert verifier.verify_output("list_snippets", given, listed, str(tmp_path))["valid"] is True
    assert verifier.verify_task("list-snippets", given, listed, None, str(tmp_path))["valid"] is True
    bent = plain_output(listed)
    bent["snippets"][0]["tokens"] = 1
    assert "not the receipt's" in verifier.verify_output("list_snippets", given, build_output(bent, SnippetsOutput), str(tmp_path))["message"]
    assert "no readable receipt" in verifier.verify_output("list_snippets", given, listed, str(tmp_path / "elsewhere"))["message"]

    task = build_output({"briefing": "weekend", "budget_tokens": 60}, BudgetInput)
    pinned = build_output(plain_output(pin_packing(task, tmp_path)), PinPackingOutput)
    assert verifier.verify_output("pin_packing", task, pinned, str(tmp_path))["valid"] is True
    bent = plain_output(pinned)
    bent["best_selection"] = bent["best_selection"][1:]
    assert verifier.verify_output("pin_packing", task, build_output(bent, PinPackingOutput), str(tmp_path))["valid"] is False
    assert rules.best(plain_output(pinned)["snippets"], 60)[0] == pinned.best_importance
