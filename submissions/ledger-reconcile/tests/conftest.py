"""Shared fixtures: a clock that ticks one millisecond per reading, and the tools and verifier called the
way NanoAgent's sandbox calls them, every value built from plain JSON."""

from __future__ import annotations

from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import CaseInput, PinOutput, ReceiptOutput, SaveInput, StatementOutput
from plugin import ledger, reconcile
from plugin.tools import get_books, get_statement, pin_reconciliation, save_reconciliation

TASK = "reconcile-month"


class Clock:
    """reconcile.now(), one millisecond later at every reading."""

    def __init__(self) -> None:
        self.ms = 0

    def __call__(self) -> str:
        self.ms += 1
        seconds, ms = divmod(self.ms, 1000)
        minutes, seconds = divmod(seconds, 60)
        return f"2026-10-21T12:{minutes:02d}:{seconds:02d}.{ms:03d}Z"


@pytest.fixture(autouse=True)
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    ticking = Clock()
    monkeypatch.setattr(reconcile, "now", ticking)
    return ticking


def sandboxed(value, cls):
    return build_output(plain_output(value), cls)


def given(case: int) -> CaseInput:
    return build_output({"case": case}, CaseInput)


def statement(case: int, workspace: Path) -> StatementOutput:
    return sandboxed(get_statement(given(case), workspace), StatementOutput)


def plain_case(case: int, workspace: Path) -> tuple[dict, dict]:
    """What the model is shown: both read tools' outputs as JSON."""
    return plain_output(get_statement(given(case), workspace)), plain_output(get_books(given(case), workspace))


def key(workspace: Path, case: int) -> PinOutput:
    return sandboxed(pin_reconciliation(given(case), workspace), PinOutput)


def save_input(case: int, matches, unmatched_bank, unmatched_books) -> SaveInput:
    plain = {
        "case": case,
        "matches": [{"bank": bank, "entries": list(entries)} for bank, entries in matches],
        "unmatched_bank": list(unmatched_bank),
        "unmatched_books": list(unmatched_books),
    }
    return build_output(plain, SaveInput)


def save(workspace: Path, case: int, matches, unmatched_bank, unmatched_books) -> ReceiptOutput:
    return sandboxed(save_reconciliation(save_input(case, matches, unmatched_bank, unmatched_books), workspace), ReceiptOutput)


def truth(reference: PinOutput) -> tuple[list, list, list]:
    return [(m.bank, list(m.entries)) for m in reference.matches], list(reference.unmatched_bank), list(reference.unmatched_books)


def output_of(summary: ReceiptOutput, **changes) -> ReceiptOutput:
    return build_output({**plain_output(summary), **changes}, ReceiptOutput)


def verdict(workspace: Path, case: int, output: ReceiptOutput, reference: PinOutput | None) -> dict:
    return verifier.verify_task(TASK, given(case), output, reference, str(workspace))


def run(workspace: Path, case: int, answer) -> dict:
    """Pin the key, save ``answer`` (matches, unmatched_bank, unmatched_books) and judge the summary."""
    reference = key(workspace, case)
    return verdict(workspace, case, save(workspace, case, *answer), reference)


def cases_with(predicate, limit: int = ledger.CASES) -> list[int]:
    return [case for case in range(limit) if predicate(ledger.generate(case))]
