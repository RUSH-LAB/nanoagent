"""The verifier restates the plugin's rules; they must agree."""

from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

from conftest import key, truth

from contract import Processor
from plugin import ledger, reconcile
from plugin.tools import case_sha256, fee_rules, rule_inputs
from verifier import rules


def test_constants_agree() -> None:
    assert rules.GENERATOR_VERSION == ledger.GENERATOR_VERSION
    assert rules.CASES == ledger.CASES
    assert (rules.MIN_LINES, rules.MAX_LINES) == (ledger.MIN_LINES, ledger.MAX_LINES)
    assert rules.ACCOUNT == ledger.ACCOUNT
    assert rules.FIRST_YEAR == ledger.FIRST_YEAR
    assert rules.DATE_WINDOW == ledger.DATE_WINDOW == reconcile.DATE_WINDOW
    assert rules.MAX_ENTRIES == reconcile.MAX_ENTRIES
    assert (rules.RECEIPT_DIR, rules.RECEIPT_FORMAT) == (reconcile.RECEIPT_DIR, reconcile.RECEIPT_FORMAT)
    assert rules.RUN_TOKEN.pattern == reconcile.RUN_TOKEN.pattern and rules.RUN_TOKEN.fullmatch(reconcile.RUN)
    fees = {p.value: (ledger.PROCESSOR_NAMES[p], points, fixed) for p, (points, fixed) in ledger.FEES.items()}
    assert rules.FEES == fees and list(rules.FEES) == [p.value for p in ledger.FEES]
    assert rules.fee_rules_match(fee_rules())


def test_periods_agree() -> None:
    for case in range(ledger.CASES):
        generated = ledger.generate(case) if case % 37 == 0 else None
        year, month, last = ledger.period_of(case)
        assert rules.period(case) == (f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last:02d}")
        if generated is not None:
            assert rules.period(case) == generated.period


def test_day_numbers_agree() -> None:
    day = date(2023, 12, 25)
    for _ in range(1200):
        text = day.isoformat()
        assert rules.day_number(text) == reconcile.day_number(text) == day.toordinal()
        assert rules.valid_date(text)
        day += timedelta(days=1)
    assert not rules.valid_date("2025-02-29") and rules.valid_date("2024-02-29") and not rules.valid_date("2025-13-01")


def test_fees_agree() -> None:
    rng = random.Random(3)
    for _ in range(2000):
        cents = rng.randint(1, 500000)
        for processor in Processor:
            points, fixed = ledger.FEES[processor]
            assert ledger.fee(cents, processor) == reconcile.fee(cents, points, fixed) == rules.fee(cents, points, fixed)
    for cents in (-12345, -1, 0, 1, 99, 100, 123456):
        assert reconcile.dollars(cents) == rules.dollars(cents)


def perturbed(rng: random.Random, matches, unmatched_bank, unmatched_books, banks, entries):
    """A reconciliation with a few random edits: swaps, drops, duplicates, unknown ids, moved entries."""
    matches = [(bank, list(paid)) for bank, paid in matches]
    unmatched_bank, unmatched_books = list(unmatched_bank), list(unmatched_books)
    for _ in range(rng.randint(0, 4)):
        move = rng.randrange(7)
        if move == 0 and len(matches) > 1:
            i, j = rng.sample(range(len(matches)), 2)
            matches[i], matches[j] = (matches[i][0], matches[j][1]), (matches[j][0], matches[i][1])
        elif move == 1 and matches:
            bank, paid = matches.pop(rng.randrange(len(matches)))
            unmatched_bank.append(bank)
            unmatched_books += paid
        elif move == 2:
            unmatched_bank.append(rng.choice(banks + ["b98"]))
        elif move == 3:
            unmatched_books.append(rng.choice(entries + ["e99"]))
        elif move == 4 and matches:
            matches[rng.randrange(len(matches))][1].append(rng.choice(entries))
        elif move == 5 and unmatched_books and matches:
            matches[rng.randrange(len(matches))][1].append(unmatched_books.pop())
        elif move == 6 and matches:
            matches[rng.randrange(len(matches))][1].clear()
    return matches, unmatched_bank, unmatched_books


def test_the_rule_checks_agree(tmp_path: Path) -> None:
    rng = random.Random(580)
    for case in range(0, ledger.CASES, 7):
        reference = key(tmp_path, case)
        plugin_side = rule_inputs(ledger.generate(case))
        verifier_side = rules.rule_inputs(reference)
        assert plugin_side[:2] == verifier_side[:2]
        banks, entries = sorted(plugin_side[0]), sorted(plugin_side[1])
        for _ in range(6):
            answer = perturbed(rng, *truth(reference), banks, entries)
            assert reconcile.problems(*plugin_side, *answer) == rules.problems(*verifier_side, *answer)
        assert rules.problems(*verifier_side, *truth(reference)) == []


def test_case_digests_and_receipt_digests_agree(tmp_path: Path) -> None:
    for case in range(0, ledger.CASES, 41):
        reference = key(tmp_path, case)
        assert rules.case_sha256(reference) == case_sha256(ledger.generate(case)) == reference.case_sha256
    receipt = {"b": [1, "x"], "a": {"z": None, "y": "é"}}
    assert rules.canonical(receipt) == reconcile.canonical(receipt) and rules.digest(receipt) == reconcile.digest(receipt)


def test_the_receipt_path_rule_agrees() -> None:
    for case in (0, 7, 999):
        relative = reconcile.receipt_path(case)
        found = rules.RECEIPT_PATH.fullmatch(relative)
        assert found and found.group(1) == reconcile.RUN and int(found.group(2)) == case
    assert rules.STAMP.fullmatch(reconcile.now())
