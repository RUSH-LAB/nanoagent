"""The verifier on contract instances built the way NanoAgent's sandbox builds them: from plain JSON."""

from __future__ import annotations

import json
import shutil
from dataclasses import replace
from pathlib import Path

import pytest
from conftest import (
    TASK,
    cases_with,
    given,
    key,
    output_of,
    plain_case,
    run,
    sandboxed,
    save,
    save_input,
    statement,
    truth,
    verdict,
)
from slimconfig import build_output, plain_output

import verifier
from contract import BankLine, BooksOutput, FeeRule, Match, Party, PinOutput, Processor, ReceiptOutput, StatementOutput
from plugin import ledger, reconcile
from plugin.tools import get_books, save_reconciliation

CASE = 7


def failing(result: dict) -> list[str]:
    return [row["id"] for row in result["details"]["constraints"] if row["ok"] is False]


def twin_case() -> int:
    return cases_with(lambda c: len({(b.day, b.cents, b.party) for _, b in c.lines}) < len(c.lines), 200)[0]


def test_the_true_reconciliation_is_valid_on_every_case(tmp_path: Path) -> None:
    for case in range(0, ledger.CASES, 9):
        result = run(tmp_path, case, truth(key(tmp_path, case)))
        assert result["valid"] is True and result["score"] == 1.0, result["message"]
        assert result["message"].startswith("All 15 checks hold")


def test_swapping_interchangeable_twins_is_still_right(tmp_path: Path) -> None:
    case = twin_case()
    generated = ledger.generate(case)
    banks = dict(generated.lines)
    twins = [b for b, line in generated.lines if sum((x.day, x.cents, x.party) == (line.day, line.cents, line.party) for x in banks.values()) == 2]
    matches, unmatched_bank, unmatched_books = truth(key(tmp_path, case))
    paid = dict(matches)
    first, second = twins
    swapped = [(b, e) for b, e in matches if b not in twins] + [(first, paid[second]), (second, paid[first])]
    assert swapped != matches
    result = run(tmp_path, case, (swapped, unmatched_bank, unmatched_books))
    assert result["valid"] is True and result["score"] == 1.0


def test_swapping_a_tie_group_is_wrong_with_partial_credit(tmp_path: Path) -> None:
    from test_generator import swappable

    generated = ledger.generate(CASE)
    b1, b2 = swappable(generated)[0]
    matches, unmatched_bank, unmatched_books = truth(key(tmp_path, CASE))
    paid = dict(matches)
    crossed = [(b, e) for b, e in matches if b not in (b1, b2)] + [(b1, paid[b2]), (b2, paid[b1])]
    result = run(tmp_path, CASE, (crossed, unmatched_bank, unmatched_books))
    assert result["valid"] is False
    assert failing(result) == ["matches-right"]
    pairs = sum(len(e) for _, e in matches)
    assert result["score"] == round((pairs - 2) / pairs, 4)  # 2 of the 13 pairs wrong, the unmatched all right
    assert result["details"]["right_pairs"] == pairs - 2


def test_leaving_everything_unmatched_scores_zero(tmp_path: Path) -> None:
    shown, books = plain_case(CASE, tmp_path)
    everything = ([], [line["id"] for line in shown["lines"]], [entry["id"] for entry in books["entries"]])
    result = run(tmp_path, CASE, everything)
    assert result["valid"] is False and result["score"] == 0.0
    assert failing(result) == ["matches-right", "unmatched-right"]


def test_unmatching_the_split_loses_its_pairs_and_its_unmatched_items(tmp_path: Path) -> None:
    matches, unmatched_bank, unmatched_books = truth(key(tmp_path, CASE))
    split = next(b for b, e in matches if len(e) == 2)
    result = run(tmp_path, CASE, ([(b, e) for b, e in matches if b != split], unmatched_bank + [split], unmatched_books + dict(matches)[split]))
    pairs = sum(len(e) for _, e in matches)
    f1 = 2 * (pairs - 2) / (pairs + pairs - 2)
    jaccard = 3 / 6  # 3 right unmatched items of the 6 the two lists hold together
    assert result["score"] == round(f1 * jaccard, 4) and result["valid"] is False


def test_an_answer_to_another_case_scores_zero(tmp_path: Path) -> None:
    reference = key(tmp_path, CASE)
    summary = save(tmp_path, CASE, *truth(reference))
    result = verdict(tmp_path, CASE, output_of(summary, case=CASE + 1), reference)
    assert result["score"] == 0.0 and failing(result) == ["output-case"]


@pytest.mark.parametrize(
    "path",
    ["ledger-reconcile/0123456789abcdef/case-8.json", "../case-7.json", "ledger-reconcile/case-7.json", "C:/x/case-7.json"],
)
def test_a_wrong_receipt_path_scores_zero(tmp_path: Path, path: str) -> None:
    reference = key(tmp_path, CASE)
    summary = save(tmp_path, CASE, *truth(reference))
    result = verdict(tmp_path, CASE, output_of(summary, receipt=path), reference)
    assert result["score"] == 0.0 and failing(result) == ["receipt-path"]


@pytest.mark.parametrize(
    "content",
    ["", "not json", "[]", '{"plugin": "ledger-reconcile"}', "{" * 5000],
    ids=["empty", "not-json", "a-list", "missing-fields", "deep"],
)
def test_a_missing_or_foreign_receipt_scores_zero(tmp_path: Path, content: str) -> None:
    reference = key(tmp_path, CASE)
    summary = save(tmp_path, CASE, *truth(reference))
    (tmp_path / summary.receipt).write_text(content, encoding="utf-8")
    result = verdict(tmp_path, CASE, summary, reference)
    assert result["score"] == 0.0 and failing(result) == ["receipt-read"]
    (tmp_path / summary.receipt).unlink()
    assert failing(verdict(tmp_path, CASE, summary, reference)) == ["receipt-read"]


def rewritten(tmp_path: Path, summary: ReceiptOutput, **changes) -> ReceiptOutput:
    """The receipt with ``changes``, saved back with its digest recomputed, and the summary to match."""
    path = tmp_path / summary.receipt
    stored = {**json.loads(path.read_text(encoding="utf-8")), **changes}
    path.write_text(json.dumps(stored), encoding="utf-8")
    counts = {"matched": len(stored["matches"]), "unmatched_bank": len(stored["unmatched_bank"]), "unmatched_books": len(stored["unmatched_books"])}
    return output_of(summary, digest=reconcile.digest(stored), **counts)


def test_an_earlier_runs_receipt_is_refused(tmp_path: Path) -> None:
    # An earlier task in this chat saved a right answer; this task's agent submits that summary again.
    reference = key(tmp_path, CASE)
    earlier = save(tmp_path, CASE, *truth(reference))
    old_run = "0123456789abcdef"
    old_path = f"ledger-reconcile/{old_run}/case-{CASE}.json"
    (tmp_path / old_path).parent.mkdir(parents=True)
    shutil.copy(tmp_path / earlier.receipt, tmp_path / old_path)
    stale = rewritten(tmp_path, output_of(earlier, receipt=old_path), run=old_run)
    later = key(tmp_path, CASE)  # the new task's key sees the old run's folder
    assert old_run in later.prior_runs
    result = verdict(tmp_path, CASE, stale, later)
    assert result["score"] == 0.0 and failing(result) == ["this-run"]
    assert "already in the workspace" in result["message"]


def test_a_receipt_saved_before_the_key_was_pinned_is_refused(tmp_path: Path) -> None:
    # The same run's folder (so not among prior_runs), but saved before this task's key: an earlier task.
    summary = save(tmp_path, CASE, *truth(key(tmp_path, CASE)))
    later = key(tmp_path, CASE)
    result = verdict(tmp_path, CASE, summary, later)
    assert result["score"] == 0.0 and failing(result) == ["this-run"]
    assert "not after this task began" in result["message"]


def test_a_receipt_stamped_the_same_millisecond_as_the_key_is_refused(tmp_path: Path) -> None:
    # Stamps are to the millisecond (and Windows clocks tick every 16 ms), so a save just before the
    # pin can carry the pin's own stamp; a real save comes seconds after the pin, never at it.
    reference = key(tmp_path, CASE)
    summary = save(tmp_path, CASE, *truth(reference))
    later = key(tmp_path, CASE)
    stamped = rewritten(tmp_path, summary, saved_at=later.pinned_at)
    result = verdict(tmp_path, CASE, stamped, later)
    assert result["score"] == 0.0 and failing(result) == ["this-run"]


def test_a_receipt_moved_to_another_runs_folder_is_refused(tmp_path: Path) -> None:
    reference = key(tmp_path, CASE)
    summary = save(tmp_path, CASE, *truth(reference))
    other = f"ledger-reconcile/fedcba9876543210/case-{CASE}.json"
    (tmp_path / other).parent.mkdir(parents=True)
    shutil.copy(tmp_path / summary.receipt, tmp_path / other)
    result = verdict(tmp_path, CASE, output_of(summary, receipt=other), reference)
    assert failing(result) == ["this-run"] and "sits in run" in result["message"]


@pytest.mark.parametrize(
    "changes, failing_id",
    [
        ({"case_sha256": "0" * 64}, "receipt-case"),
        ({"generator": 2}, "receipt-case"),
        ({"case": CASE + 1}, "receipt-case"),
    ],
    ids=["other-case-data", "other-generator", "other-case"],
)
def test_a_receipt_for_other_case_data_is_refused(tmp_path: Path, changes: dict, failing_id: str) -> None:
    reference = key(tmp_path, CASE)
    summary = rewritten(tmp_path, save(tmp_path, CASE, *truth(reference)), **changes)
    result = verdict(tmp_path, CASE, summary, reference)
    assert result["score"] == 0.0 and failing(result) == [failing_id]


def test_a_summary_that_is_not_the_receipts_is_refused(tmp_path: Path) -> None:
    reference = key(tmp_path, CASE)
    summary = save(tmp_path, CASE, *truth(reference))
    assert failing(verdict(tmp_path, CASE, output_of(summary, digest="f" * 64), reference)) == ["digest-matches"]
    assert failing(verdict(tmp_path, CASE, output_of(summary, matched=summary.matched + 1), reference)) == ["counts-match"]
    # Saving again replaces the receipt: the first save's summary no longer matches it.
    save(tmp_path, CASE, *truth(reference))
    assert failing(verdict(tmp_path, CASE, summary, reference)) == ["digest-matches"]


def test_a_hand_written_receipt_that_breaks_the_rules_is_refused(tmp_path: Path) -> None:
    reference = key(tmp_path, CASE)
    summary = save(tmp_path, CASE, *truth(reference))
    stored = json.loads((tmp_path / summary.receipt).read_text(encoding="utf-8"))
    broken = rewritten(tmp_path, summary, matches=stored["matches"][1:])  # a bank line and its entries vanish
    result = verdict(tmp_path, CASE, broken, reference)
    assert result["score"] == 0.0 and failing(result) == ["receipt-rules"]


def test_a_missing_answer_key_scores_zero(tmp_path: Path) -> None:
    summary = save(tmp_path, CASE, *truth(key(tmp_path, CASE)))
    result = verdict(tmp_path, CASE, summary, None)
    assert result["score"] == 0.0 and failing(result) == ["answer-key"]


def tampered(reference: PinOutput, **changes) -> PinOutput:
    return sandboxed(replace(reference, **changes), PinOutput)


def first_line(reference: PinOutput, **changes) -> list[BankLine]:
    return [replace(reference.lines[0], **changes)] + list(reference.lines[1:])


@pytest.mark.parametrize(
    "change, failing_id",
    [
        (lambda r: {"case": CASE + 1}, "key-case"),
        (lambda r: {"generator": 2}, "key-generator"),
        (lambda r: {"lines": first_line(r, amount=r.lines[0].amount + 1)}, "key-data"),
        (lambda r: {"lines": first_line(r, date="2025-09-01")}, "key-data"),
        (lambda r: {"lines": list(r.lines[:-1])}, "key-data"),
        (lambda r: {"lines": first_line(r, id="b99")}, "key-data"),
        (lambda r: {"fee_rules": [replace(r.fee_rules[0], percent=1.9)] + list(r.fee_rules[1:])}, "key-data"),
        (lambda r: {"parties": list(reversed(r.parties))}, "key-data"),
        (lambda r: {"parties": [Party(id=r.parties[0].id, counterparty=" ")] + list(r.parties[1:])}, "key-data"),
        (lambda r: {"case_sha256": "0" * 64}, "key-data"),
        (lambda r: {"matches": list(r.matches[1:])}, "key-matching"),
        (lambda r: {"unmatched_bank": [], "matches": list(r.matches) + [Match(bank=b, entries=[]) for b in r.unmatched_bank]}, "key-matching"),
        (lambda r: {"unmatched_books": list(r.unmatched_books) * 2}, "key-matching"),
        (lambda r: {"matches": list(reversed(r.matches))}, "key-matching"),
        (lambda r: {"pinned_at": "yesterday"}, "key-clock"),
        (lambda r: {"prior_runs": ["b", "a"]}, "key-clock"),
    ],
    ids=[
        "other-case", "other-generator", "amount-changed", "date-outside", "line-dropped", "id-renamed", "fee-changed",
        "parties-reordered", "blank-party", "digest-changed", "match-dropped", "no-unmatched", "duplicate-unmatched",
        "matches-reordered", "bad-clock", "bad-runs",
    ],
)
def test_a_tampered_answer_key_is_refused(tmp_path: Path, change, failing_id: str) -> None:
    reference = key(tmp_path, CASE)
    summary = save(tmp_path, CASE, *truth(reference))
    broken = tampered(reference, **change(reference))
    result = verdict(tmp_path, CASE, summary, broken)
    assert result["valid"] is False and result["score"] == 0.0
    assert failing(result) == [failing_id]
    assert verifier.verify_output("pin_reconciliation", given(CASE), broken, str(tmp_path))["valid"] is False


def test_a_key_without_exactly_one_split_is_refused(tmp_path: Path) -> None:
    reference = key(tmp_path, CASE)
    split = next(m for m in reference.matches if len(m.entries) == 2)
    halves = [Match(bank=split.bank, entries=split.entries[:1])]
    matches = sorted([m for m in reference.matches if m.bank != split.bank] + halves, key=lambda m: m.bank)
    # The split bank line now pays one entry: its amount no longer adds up, and the key has no split.
    broken = tampered(reference, matches=matches, unmatched_books=sorted(list(reference.unmatched_books) + split.entries[1:]))
    rows = verifier.verify_output("pin_reconciliation", given(CASE), broken, str(tmp_path))
    assert rows["valid"] is False


@pytest.mark.parametrize("tool", ["get_statement", "get_books", "save_reconciliation", "pin_reconciliation"])
def test_inputs_must_name_an_existing_case(tool: str) -> None:
    def value(case):
        if tool == "save_reconciliation":
            return save_input(case, [], [], [])
        return given(case)

    assert verifier.verify_input(tool, value(0))["valid"] is True
    assert verifier.verify_input(tool, value(ledger.CASES - 1))["valid"] is True
    assert verifier.verify_input(tool, value(-1))["valid"] is False
    assert verifier.verify_input(tool, value(ledger.CASES))["valid"] is False


def test_save_inputs_must_name_ids_of_the_right_form() -> None:
    assert verifier.verify_input("save_reconciliation", save_input(CASE, [("b01", ["e01"])], ["b02"], ["e03"]))["valid"] is True
    assert verifier.verify_input("save_reconciliation", save_input(CASE, [("e01", ["b01"])], [], []))["valid"] is False
    assert verifier.verify_input("save_reconciliation", save_input(CASE, [], ["line 3"], []))["valid"] is False


def test_get_statement_output_is_checked(tmp_path: Path) -> None:
    shown = statement(CASE, tmp_path)
    assert verifier.verify_output("get_statement", given(CASE), shown, str(tmp_path))["valid"] is True
    lines = shown.lines
    cases = {
        "other case": replace(shown, case=CASE + 1),
        "other month": replace(shown, period_start="2025-09-01"),
        "a line missing": replace(shown, lines=lines[:-1][:11]),
        "duplicate id": replace(shown, lines=[replace(lines[0], id=lines[1].id)] + lines[1:]),
        "out of date order": replace(shown, lines=[lines[-1]] + lines[:-1]),
        "date outside the month": replace(shown, lines=[replace(lines[0], date="2025-07-31")] + lines[1:]),
        "fee rule changed": replace(shown, fee_rules=[FeeRule(processor=Processor.STRIPE, percent=0.0, fixed=0.0, rule="free")] + shown.fee_rules[1:]),
        "payout as money out": replace(shown, lines=[replace(lines[0], processor=Processor.STRIPE, amount=-5.0)] + lines[1:]),
        "fraction of a cent": replace(shown, lines=[replace(lines[0], amount=1.234)] + lines[1:]),
    }
    for name, bad in cases.items():
        result = verifier.verify_output("get_statement", given(CASE), sandboxed(bad, StatementOutput), str(tmp_path))
        assert result["valid"] is False, name


def test_get_books_output_is_checked(tmp_path: Path) -> None:
    shown = sandboxed(get_books(given(CASE), tmp_path), BooksOutput)
    assert verifier.verify_output("get_books", given(CASE), shown, str(tmp_path))["valid"] is True
    entries = shown.entries
    cases = {
        "other case": replace(shown, case=CASE + 1),
        "no entries": replace(shown, entries=[]),
        "id gap": replace(shown, entries=entries[:-1] + [replace(entries[-1], id="e50")]),
        "blank memo": replace(shown, entries=[replace(entries[0], memo=" ")] + entries[1:]),
        "out of date order": replace(shown, entries=[entries[-1]] + entries[:-1]),
    }
    for name, bad in cases.items():
        result = verifier.verify_output("get_books", given(CASE), sandboxed(bad, BooksOutput), str(tmp_path))
        assert result["valid"] is False, name


def test_save_output_is_checked(tmp_path: Path) -> None:
    answer = truth(key(tmp_path, CASE))
    asked = save_input(CASE, *answer)
    summary = sandboxed(save_reconciliation(asked, tmp_path), ReceiptOutput)
    assert verifier.verify_output("save_reconciliation", asked, summary, str(tmp_path))["valid"] is True
    other_answer = save_input(CASE, answer[0][1:], answer[1] + [answer[0][0][0]], answer[2] + answer[0][0][1])
    cases = {
        "other case": (asked, output_of(summary, case=CASE + 1)),
        "wrong digest": (asked, output_of(summary, digest="0" * 64)),
        "wrong counts": (asked, output_of(summary, unmatched_bank=9)),
        "no such file": (asked, output_of(summary, receipt=f"ledger-reconcile/{reconcile.RUN}/case-8.json")),
        "not what was asked": (other_answer, summary),
    }
    for name, (given_input, bad) in cases.items():
        assert verifier.verify_output("save_reconciliation", given_input, bad, str(tmp_path))["valid"] is False, name


def test_the_verdict_is_deterministic_and_small(tmp_path: Path) -> None:
    shown, books = plain_case(CASE, tmp_path)
    reference = key(tmp_path, CASE)
    for answer in (truth(reference), ([], [line["id"] for line in shown["lines"]], [entry["id"] for entry in books["entries"]])):
        summary = save(tmp_path, CASE, *answer)
        first = json.dumps(verdict(tmp_path, CASE, summary, reference), sort_keys=True)
        second = json.dumps(verdict(tmp_path, CASE, summary, reference), sort_keys=True)
        assert first == second
        assert len(first) < 8000, "the verdict lands in the chat's context: keep it small"


def test_the_largest_wrong_verdicts_stay_small(tmp_path: Path) -> None:
    import agents

    worst = 0
    for case in range(0, ledger.CASES, 25):
        shown, books = plain_case(case, tmp_path)
        rng = __import__("random").Random(case)
        result = run(tmp_path, case, agents.random_fit(shown, books, rng))
        worst = max(worst, len(json.dumps(result)))
    assert worst < 8000


def test_task_and_output_classes(tmp_path: Path) -> None:
    summary = save(tmp_path, CASE, *truth(key(tmp_path, CASE)))
    assert build_output(plain_output(summary), ReceiptOutput) == summary
    assert TASK == "reconcile-month"
