from __future__ import annotations

import json
from pathlib import Path

import pytest
from conftest import given, key, plain_case, save, save_input, truth

from contract import Processor
from plugin import ledger, reconcile
from plugin.tools import get_books, get_statement, pin_reconciliation, save_reconciliation

CASE = 7


def test_the_read_tools_show_one_month_and_write_nothing(tmp_path: Path) -> None:
    shown, books = plain_case(CASE, tmp_path)
    assert shown["case"] == books["case"] == CASE
    assert (shown["period_start"], shown["period_end"]) == ("2025-08-01", "2025-08-31")
    assert [line["date"] for line in shown["lines"]] == sorted(line["date"] for line in shown["lines"])
    assert [entry["date"] for entry in books["entries"]] == sorted(entry["date"] for entry in books["entries"])
    assert {rule["processor"] for rule in shown["fee_rules"]} == {p.value for p in Processor}
    assert not list(tmp_path.iterdir()), "reading a case writes nothing"


def test_the_read_tools_never_show_the_answer(tmp_path: Path) -> None:
    for case in range(0, ledger.CASES, 50):
        text = json.dumps(plain_case(case, tmp_path))
        generated = ledger.generate(case)
        hidden = {item.party for _, item in generated.lines + generated.entries if not item.party.isalpha()}
        hidden |= {item.via for _, item in generated.entries if item.via}
        assert hidden and not [word for word in hidden if word in text], "counterparty keys stay out of sight"
        assert "matches" not in text and "unmatched" not in text and "seed" not in text


def test_the_fee_rules_say_what_the_tools_compute() -> None:
    rules = {rule.processor: rule for rule in get_statement(given(0), Path(".")).fee_rules}
    assert (rules[Processor.STRIPE].percent, rules[Processor.STRIPE].fixed) == (2.9, 0.3)
    assert rules[Processor.STRIPE].rule == "Stripe pays out each card payment less its fee: 2.9% of the payment, rounded half up to the cent, plus $0.30"
    assert ledger.fee(125000, Processor.STRIPE) == 3655  # 1,250.00 * 2.9% = 36.25, + 0.30
    assert ledger.fee(105, Processor.SQUARE) == 18  # 2.73 cents rounds to 3, + 15
    assert ledger.net(150000, Processor.PAYPAL) == 150000 - (5235 + 49)


def test_save_writes_this_runs_receipt(tmp_path: Path) -> None:
    summary = save(tmp_path, CASE, *truth(key(tmp_path, CASE)))
    assert summary.receipt == f"ledger-reconcile/{reconcile.RUN}/case-{CASE}.json"
    stored = json.loads((tmp_path / summary.receipt).read_text(encoding="utf-8"))
    assert stored["run"] == reconcile.RUN and stored["case"] == CASE and stored["generator"] == ledger.GENERATOR_VERSION
    assert reconcile.digest(stored) == summary.digest
    assert (summary.matched, summary.unmatched_bank, summary.unmatched_books) == (12, 2, 1)
    assert [path.name for path in (tmp_path / "ledger-reconcile" / reconcile.RUN).iterdir()] == [f"case-{CASE}.json"]


def test_saving_again_replaces_the_receipt(tmp_path: Path) -> None:
    matches, unmatched_bank, unmatched_books = truth(key(tmp_path, CASE))
    first = save(tmp_path, CASE, matches, unmatched_bank, unmatched_books)
    second = save(tmp_path, CASE, list(reversed(matches)), unmatched_bank, unmatched_books)
    assert first.receipt == second.receipt
    assert first.digest != second.digest  # saved_at differs; the reconciliation is the same, sorted
    stored = json.loads((tmp_path / second.receipt).read_text(encoding="utf-8"))
    assert reconcile.digest(stored) == second.digest


def broken_saves(matches, unmatched_bank, unmatched_books):
    split = next(i for i, (_bank, entries) in enumerate(matches) if len(entries) == 2)
    single = next(i for i, (_bank, entries) in enumerate(matches) if len(entries) == 1)
    bank, entries = matches[single]
    return {
        "unknown bank line": ([("b99", entries)] + matches[:single] + matches[single + 1 :], unmatched_bank + [bank], unmatched_books, "b99 is not a bank line"),
        "unknown entry": (matches, unmatched_bank, unmatched_books + ["e77"], "e77 is not a book entry"),
        "id used twice": (matches, unmatched_bank + [bank], unmatched_books, f"{bank} is used 2 times"),
        "id missing": (matches[:single] + matches[single + 1 :], unmatched_bank, unmatched_books + entries, f"{bank} is in no match and not in unmatched_bank"),
        "three entries": (
            [(bank, entries + list(matches[split][1]))] + [m for i, m in enumerate(matches) if i not in (single, split)],
            unmatched_bank + [matches[split][0]],
            unmatched_books,
            "a match pays one or two entries, not 3",
        ),
        "split dropped to one": (
            matches[:split] + [(matches[split][0], matches[split][1][:1])] + matches[split + 1 :],
            unmatched_bank,
            unmatched_books + matches[split][1][1:],
            f"{matches[split][0]} is",
        ),
    }


def test_save_refuses_with_every_problem_and_writes_nothing(tmp_path: Path) -> None:
    answer = truth(key(tmp_path, CASE))
    for name, (matches, unmatched_bank, unmatched_books, needle) in broken_saves(*answer).items():
        with pytest.raises(ValueError) as refused:
            save_reconciliation(save_input(CASE, matches, unmatched_bank, unmatched_books), tmp_path)
        assert needle in str(refused.value), name
        assert str(refused.value).startswith("Not saved:"), name
    assert not (tmp_path / "ledger-reconcile").exists()


def refusal(tmp_path: Path, matches, unmatched_bank, unmatched_books) -> str:
    with pytest.raises(ValueError) as refused:
        save_reconciliation(save_input(CASE, matches, unmatched_bank, unmatched_books), tmp_path)
    return str(refused.value)


def test_save_names_the_amount_date_and_fee_rules(tmp_path: Path) -> None:
    case = ledger.generate(CASE)
    lines, books = dict(case.lines), dict(case.entries)
    matches, unmatched_bank, unmatched_books = truth(key(tmp_path, CASE))
    paid = dict(matches)
    # Amount: the payroll debit and the cleared check, crossed.
    payroll = next(b for b, line in lines.items() if line.party == "gusto-net")
    check = next(b for b, line in lines.items() if line.descriptor.startswith("CHECK "))
    crossed = [(b, e) for b, e in matches if b not in (payroll, check)] + [(payroll, paid[check]), (check, paid[payroll])]
    text = refusal(tmp_path, crossed, unmatched_bank, unmatched_books)
    entry = paid[check][0]
    assert f"{payroll} is {reconcile.dollars(lines[payroll].cents)}, but {entry} is {reconcile.dollars(books[entry].cents)}" in text
    # Date: the payroll debit cannot pay the check written days before it... or after it.
    if not 0 <= lines[payroll].day - books[entry].day <= 3:
        assert f"{payroll} ({case.date(lines[payroll].day)}) cannot pay {entry} ({case.date(books[entry].day)})" in text
    late = next(e for e, item in books.items() if item.day > lines[payroll].day)
    others = [(b, [x for x in es if x != late]) for b, es in matches]
    others = [(b, es) for b, es in others if es and b != payroll]
    text = refusal(tmp_path, others + [(payroll, [late])], unmatched_bank + [b for b, es in matches if b not in dict(others) and b != payroll], [])
    assert f"{payroll} ({case.date(lines[payroll].day)}) cannot pay {late} ({case.date(books[late].day)})" in text
    # Fee: the Square payout given only one of its two card payments.
    payout = next(b for b, line in lines.items() if line.processor is not None)
    first, second = paid[payout]
    halved = [(b, e) for b, e in matches if b != payout] + [(payout, [first])]
    text = refusal(tmp_path, halved, unmatched_bank, unmatched_books + [second])
    after_fee = books[first].cents - ledger.fee(books[first].cents, lines[payout].processor)
    assert (
        f"{payout} is a Square payout of {reconcile.dollars(lines[payout].cents)}, but {first} less Square's fee"
        f" (2.6% + $0.15 each) come to {reconcile.dollars(after_fee)}"
    ) in text


def test_two_splits_are_refused(tmp_path: Path) -> None:
    # Case 7: b01 is a Square payout of e01 + e02; give another bank line two entries as well.
    matches, unmatched_bank, unmatched_books = truth(key(tmp_path, CASE))
    singles = [(b, e) for b, e in matches if len(e) == 1]
    (b1, e1), (b2, e2) = singles[:2]
    doubled = [(b, e) for b, e in matches if b not in (b1, b2)] + [(b1, e1 + e2)]
    with pytest.raises(ValueError, match="only one bank line in a case does"):
        save_reconciliation(save_input(CASE, doubled, unmatched_bank + [b2], unmatched_books), tmp_path)


@pytest.mark.parametrize("case", [-1, ledger.CASES])
@pytest.mark.parametrize("tool", [get_statement, get_books, pin_reconciliation])
def test_refuses_a_case_out_of_range(tmp_path: Path, tool, case: int) -> None:
    with pytest.raises(ValueError, match="case must be from 0"):
        tool(given(case), tmp_path)


def test_pin_names_the_runs_already_in_the_workspace(tmp_path: Path) -> None:
    for run in ("0123456789abcdef", "fedcba9876543210"):
        (tmp_path / "ledger-reconcile" / run).mkdir(parents=True)
    (tmp_path / "ledger-reconcile" / "not-a-run").mkdir()
    (tmp_path / "ledger-reconcile" / reconcile.RUN).mkdir()
    reference = pin_reconciliation(given(CASE), tmp_path)
    assert reference.prior_runs == ["0123456789abcdef", "fedcba9876543210"]
    assert reference.generator == ledger.GENERATOR_VERSION
    assert reference.pinned_at.startswith("2026-10-21T12:") and reference.pinned_at.endswith("Z")


def test_the_example_case_reads_as_a_month_of_books(tmp_path: Path) -> None:
    shown, books = plain_case(CASE, tmp_path)
    descriptors = " ".join(line["descriptor"] for line in shown["lines"])
    memos = " ".join(entry["memo"] for entry in books["entries"])
    assert "SQUARE INC TRANSFER" in descriptors and "GUSTO NET" in descriptors and "INTEREST PAYMENT" in descriptors
    assert "paid by card, Square" in memos and "Payroll – net pay" in memos
