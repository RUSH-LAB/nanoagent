"""The tools: the answer key (pin_packing) and the snippets the agent packs from (list_snippets), each a
function of the bundled data and the rules."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from contract import BudgetInput, PackingOutput, PinPackingOutput, Snippet, SnippetsInput, SnippetsOutput
from plugin import rules
from plugin.data import BRIEFINGS


def briefing(name: str) -> list[dict]:
    """The bundled briefing ``name``, sized, checked against its recorded hash."""
    snippets = rules.sized(BRIEFINGS[name])
    problem = rules.briefing_problem(name, snippets)
    if problem:
        raise ValueError(f"briefing {name}: {problem}")
    return snippets


def check_budget(budget: int) -> None:
    if not rules.MIN_BUDGET <= budget <= rules.MAX_BUDGET:
        raise ValueError(f"budget_tokens must be {rules.MIN_BUDGET} to {rules.MAX_BUDGET}, not {budget}")


def receipt_path(workspace: Path, name: str) -> Path:
    return workspace / rules.RECEIPTS / f"{name}.json"


def now() -> str:
    """The clock, a UTC time YYYY-MM-DDTHH:MM:SSZ: the answer key records when it was pinned and a receipt when it was
    written, so the verifier can tell a receipt of this run from one an earlier run left in the workspace."""
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def list_snippets(given: SnippetsInput, workspace: Path) -> SnippetsOutput:
    """Every snippet with its tokens, with a receipt of the briefing it read under the workspace."""
    snippets = briefing(given.briefing.value)
    digest = rules.sha256(snippets)
    receipt = {"briefing": given.briefing.value, "briefing_sha256": digest, "snippets": snippets, "written_at": now()}
    path = receipt_path(workspace, given.briefing.value)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(rules.canonical(receipt) + "\n", encoding="utf-8")
    return SnippetsOutput(briefing=given.briefing, briefing_sha256=digest, snippets=[Snippet(**snippet) for snippet in snippets])


def pin_packing(given: BudgetInput, workspace: Path) -> PinPackingOutput:
    """The answer key: the briefing and the best importance any selection within the budget reaches."""
    check_budget(given.budget_tokens)
    snippets = briefing(given.briefing.value)
    importance, used, chosen = rules.best(snippets, given.budget_tokens)
    return PinPackingOutput(
        briefing=given.briefing,
        budget_tokens=given.budget_tokens,
        pinned_at=now(),
        briefing_sha256=rules.sha256(snippets),
        snippets=[Snippet(**snippet) for snippet in snippets],
        best_importance=importance,
        best_tokens=used,
        best_selection=chosen,
    )


def expected_output(given: BudgetInput) -> PackingOutput:
    """One correct pack-briefing submission: the answer key's best selection (used by tests)."""
    pinned = pin_packing(given, Path("."))
    return PackingOutput(
        briefing=pinned.briefing,
        budget_tokens=pinned.budget_tokens,
        selected=pinned.best_selection,
        total_tokens=pinned.best_tokens,
        total_importance=pinned.best_importance,
    )
