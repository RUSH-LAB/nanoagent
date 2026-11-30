"""The four tools: read a case's statement and books (what the model sees), save its reconciliation after
checking the rules (what it does), and pin the true matching (what it never sees)."""

from __future__ import annotations

from pathlib import Path

from contract import (
    BankLine,
    BookEntry,
    BooksOutput,
    CaseInput,
    FeeRule,
    Match,
    Party,
    PinOutput,
    ReceiptOutput,
    SaveInput,
    StatementOutput,
)
from plugin import ledger, reconcile


def fee_rules() -> list[FeeRule]:
    rules = []
    for processor, (points, fixed) in ledger.FEES.items():
        name = ledger.PROCESSOR_NAMES[processor]
        percent = points / 100
        text = (
            f"{name} pays out each card payment less its fee: {percent:g}% of the payment, rounded half up to the"
            f" cent, plus ${reconcile.dollars(fixed)}"
        )
        rules.append(FeeRule(processor=processor, percent=percent, fixed=fixed / 100, rule=text))
    return rules


def bank_lines(case: ledger.Case) -> list[BankLine]:
    return [
        BankLine(id=key, date=case.date(line.day), descriptor=line.descriptor, amount=line.cents / 100, processor=line.processor)
        for key, line in case.lines
    ]


def book_entries(case: ledger.Case) -> list[BookEntry]:
    return [
        BookEntry(id=key, date=case.date(entry.day), memo=entry.memo, vendor=entry.vendor, amount=entry.cents / 100)
        for key, entry in case.entries
    ]


def case_sha256(case: ledger.Case) -> str:
    """SHA-256 of everything the two read tools show of the case (the verifier restates it)."""
    start, end = case.period
    shown = {
        "case": case.case,
        "generator": ledger.GENERATOR_VERSION,
        "account": ledger.ACCOUNT,
        "period": [start, end],
        "fee_rules": [[p.value, points, fixed] for p, (points, fixed) in ledger.FEES.items()],
        "lines": [[k, case.date(b.day), b.descriptor, b.cents, b.processor.value if b.processor else None] for k, b in case.lines],
        "entries": [[k, case.date(e.day), e.memo, e.vendor, e.cents] for k, e in case.entries],
    }
    return reconcile.sha256_text(reconcile.canonical(shown))


def get_statement(given: CaseInput, workspace: Path) -> StatementOutput:
    case = ledger.generate(given.case)
    start, end = case.period
    return StatementOutput(
        case=given.case, account=ledger.ACCOUNT, period_start=start, period_end=end, fee_rules=fee_rules(), lines=bank_lines(case)
    )


def get_books(given: CaseInput, workspace: Path) -> BooksOutput:
    case = ledger.generate(given.case)
    start, end = case.period
    return BooksOutput(case=given.case, period_start=start, period_end=end, entries=book_entries(case))


def rule_inputs(case: ledger.Case):
    """The case as reconcile.problems takes it."""
    lines = {key: (case.date(b.day), b.cents, b.processor.value if b.processor else None) for key, b in case.lines}
    entries = {key: (case.date(e.day), e.cents) for key, e in case.entries}
    fees = {p.value: (ledger.PROCESSOR_NAMES[p], points, fixed) for p, (points, fixed) in ledger.FEES.items()}
    return lines, entries, fees


def save_reconciliation(given: SaveInput, workspace: Path) -> ReceiptOutput:
    """Check the reconciliation against the rules; refuse it with every problem, or save it as this run's receipt."""
    case = ledger.generate(given.case)
    matches = [(match.bank, list(match.entries)) for match in given.matches]
    found = reconcile.problems(*rule_inputs(case), matches, list(given.unmatched_bank), list(given.unmatched_books))
    if found:
        plural = "problem" if len(found) == 1 else "problems"
        raise ValueError(
            f"Not saved: {len(found)} {plural}. Fix them and call save_reconciliation again with the whole reconciliation:\n- "
            + "\n- ".join(found)
        )
    receipt = {
        "plugin": "ledger-reconcile",
        "format": reconcile.RECEIPT_FORMAT,
        "run": reconcile.RUN,
        "case": given.case,
        "generator": ledger.GENERATOR_VERSION,
        "case_sha256": case_sha256(case),
        "saved_at": reconcile.now(),
        "matches": [{"bank": bank, "entries": sorted(paid)} for bank, paid in sorted(matches)],
        "unmatched_bank": sorted(given.unmatched_bank),
        "unmatched_books": sorted(given.unmatched_books),
    }
    path = reconcile.write_receipt(workspace, given.case, receipt)
    return ReceiptOutput(
        case=given.case,
        receipt=path,
        digest=reconcile.digest(receipt),
        matched=len(matches),
        unmatched_bank=len(given.unmatched_bank),
        unmatched_books=len(given.unmatched_books),
    )


def pin_reconciliation(given: CaseInput, workspace: Path) -> PinOutput:
    """The answer key: the case as shown, every item's counterparty, the true matching, and which runs'
    receipts were already in the workspace (this task's run starts after the key, so it is none of them)."""
    pinned_at = reconcile.now()
    case = ledger.generate(given.case)
    start, end = case.period
    parties = [Party(id=key, counterparty=line.party) for key, line in case.lines]
    parties += [Party(id=key, counterparty=entry.party) for key, entry in case.entries]
    return PinOutput(
        case=given.case,
        generator=ledger.GENERATOR_VERSION,
        case_sha256=case_sha256(case),
        pinned_at=pinned_at,
        prior_runs=[run for run in reconcile.runs_in(workspace) if run != reconcile.RUN],
        account=ledger.ACCOUNT,
        period_start=start,
        period_end=end,
        fee_rules=fee_rules(),
        lines=bank_lines(case),
        entries=book_entries(case),
        parties=parties,
        matches=[Match(bank=bank, entries=list(paid)) for bank, paid in case.matches],
        unmatched_bank=list(case.unmatched_bank),
        unmatched_books=list(case.unmatched_books),
    )
