"""The tools: the snippets and their receipt, and the answer key, built into their contract classes."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

from contract import Briefing, BudgetInput, PinPackingOutput, SnippetsInput, SnippetsOutput
from plugin import rules
from plugin.budget import expected_output, list_snippets, pin_packing, receipt_path


def test_list_snippets_gives_the_sized_briefing_and_writes_its_receipt(tmp_path: Path) -> None:
    listed = list_snippets(build_output({"briefing": "morning-brief"}, SnippetsInput), tmp_path)
    build_output(plain_output(listed), SnippetsOutput)
    assert listed.briefing is Briefing.MORNING_BRIEF and [snippet.id for snippet in listed.snippets] == [f"s0{index}" for index in range(1, 10)]
    assert all(snippet.tokens == len(snippet.text.split()) for snippet in listed.snippets)
    receipt = json.loads(receipt_path(tmp_path, "morning-brief").read_text())
    assert receipt["briefing"] == "morning-brief"
    assert receipt["briefing_sha256"] == listed.briefing_sha256 == rules.sha256(receipt["snippets"]) == rules.DATA_SHA256["morning-brief"]
    assert receipt["snippets"] == plain_output(listed)["snippets"]


def test_pin_packing_gives_the_rules_answer(tmp_path: Path) -> None:
    pinned = pin_packing(build_output({"briefing": "morning-brief", "budget_tokens": 60}, BudgetInput), tmp_path)
    build_output(plain_output(pinned), PinPackingOutput)
    snippets = plain_output(pinned)["snippets"]
    assert (pinned.best_importance, pinned.best_tokens, pinned.best_selection) == rules.best(snippets, 60)
    assert sum(snippet["tokens"] for snippet in snippets if snippet["id"] in pinned.best_selection) == pinned.best_tokens <= 60
    assert not list(tmp_path.iterdir()), "the answer key writes nothing"
    expected = expected_output(build_output({"briefing": "weekend", "budget_tokens": 0}, BudgetInput))
    assert (expected.selected, expected.total_tokens, expected.total_importance) == ([], 0, 0)


@pytest.mark.parametrize("budget", [-1, 10001])
def test_a_budget_out_of_range_is_refused(tmp_path: Path, budget: int) -> None:
    with pytest.raises(ValueError, match="budget_tokens must be 0 to 10000"):
        pin_packing(build_output({"briefing": "weekend", "budget_tokens": budget}, BudgetInput), tmp_path)


def test_an_unknown_briefing_is_refused_by_the_contract() -> None:
    with pytest.raises(ValueError, match="not a valid Briefing"):
        build_output({"briefing": "evening"}, SnippetsInput)
