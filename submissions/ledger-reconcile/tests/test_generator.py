"""The generator: fixed by the case number alone, realistic in shape, ambiguous by amount and date, and
with one right answer up to swapping interchangeable items."""

from __future__ import annotations

import hashlib
from collections import Counter
from itertools import combinations

import pytest

from plugin import ledger, reconcile
from plugin.tools import rule_inputs

ALL = range(ledger.CASES)


def dump(case: ledger.Case) -> str:
    lines = [f"{k} {case.date(b.day)} {b.cents} {b.processor} {b.descriptor} {b.party}" for k, b in case.lines]
    entries = [f"{k} {case.date(e.day)} {e.cents} {e.memo} {e.vendor} {e.party} {e.via}" for k, e in case.entries]
    return "\n".join([*lines, *entries, repr(case.matches), repr(case.unmatched_bank), repr(case.unmatched_books)])


def pinned_digest() -> str:
    return hashlib.sha256("\n\n".join(dump(ledger.generate(n)) for n in range(50)).encode()).hexdigest()


def test_the_generator_is_pinned() -> None:
    # SHA-256 of cases 0 to 49 as GENERATOR_VERSION 1 makes them: a changed generator must change its version.
    assert ledger.GENERATOR_VERSION == 1
    assert pinned_digest() == "43579e27b65c402d8b66b04cf9b1d9c9bfe211a060ab22c5db684a00c698f31b"


def test_the_seed_is_sha256_of_the_case_name() -> None:
    stream = ledger.Stream(7)
    seed = hashlib.sha256(b"ledger-reconcile:7").digest()
    first = int.from_bytes(hashlib.sha256(seed + (0).to_bytes(8, "big")).digest()[:8], "big")
    assert stream.bits() == first


def test_a_case_is_the_same_every_time() -> None:
    first = [dump(ledger.generate(n)) for n in range(0, ledger.CASES, 97)]
    ledger.generate.cache_clear()
    assert [dump(ledger.generate(n)) for n in range(0, ledger.CASES, 97)] == first


@pytest.mark.parametrize("case", [-1, ledger.CASES])
def test_refuses_a_case_out_of_range(case: int) -> None:
    with pytest.raises(ValueError, match="case must be from 0"):
        ledger.generate(case)


def test_every_case_has_the_fixed_shape() -> None:
    splits = Counter()
    for n in ALL:
        case = ledger.generate(n)
        assert ledger.MIN_LINES <= len(case.lines) <= ledger.MAX_LINES
        assert sorted(k for k, _ in case.lines) == [f"b{i:02d}" for i in range(1, len(case.lines) + 1)]
        assert sorted(k for k, _ in case.entries) == [f"e{i:02d}" for i in range(1, len(case.entries) + 1)]
        assert [b.day for _, b in case.lines] == sorted(b.day for _, b in case.lines)
        assert [e.day for _, e in case.entries] == sorted(e.day for _, e in case.entries)
        assert all(1 <= item.day <= case.last for _, item in case.lines + case.entries)
        assert sum(len(entries) == 2 for _, entries in case.matches) == 1
        assert all(1 <= len(entries) <= 2 for _, entries in case.matches)
        assert 1 <= len(case.unmatched_bank) <= 2 and 1 <= len(case.unmatched_books) <= 2
        assert any(b.processor is not None for _, b in case.lines), "every case has a fee"
        assert reconcile.problems(*rule_inputs(case), [(b, list(e)) for b, e in case.matches], list(case.unmatched_bank), list(case.unmatched_books)) == []
        splits[next(len({case_entry(case, e).party for e in entries}) for _, entries in case.matches if len(entries) == 2)] += 1
    assert set(splits) == {1, 2}, "splits by one counterparty and payouts of two customers both occur"


def case_entry(case: ledger.Case, entry_id: str) -> ledger.Entry:
    return dict(case.entries)[entry_id]


def item_key(case: ledger.Case, item_id: str) -> tuple:
    item = dict(case.lines).get(item_id) or dict(case.entries)[item_id]
    return (item_id[0], item.day, item.cents, item.party)


def swappable(case: ledger.Case) -> list[tuple[str, str]]:
    """Pairs of one-entry matches with different counterparties whose entries could swap under the rules."""
    lines, entries, fees = rule_inputs(case)
    singles = [(bank, paid[0]) for bank, paid in case.matches if len(paid) == 1]
    found = []
    for (b1, e1), (b2, e2) in combinations(singles, 2):
        if item_key(case, e1)[3] == item_key(case, e2)[3]:
            continue
        crossed = [(b1, [e2]), (b2, [e1])]
        others = [(b, list(p)) for b, p in case.matches if b not in (b1, b2)]
        if not reconcile.problems(lines, entries, fees, others + crossed, list(case.unmatched_bank), list(case.unmatched_books)):
            found.append((b1, b2))
    return found


def test_amount_and_date_alone_never_identify_the_matching() -> None:
    for n in ALL:
        case = ledger.generate(n)
        entries = dict(case.entries)
        groups = {abs(entries[dict(case.matches)[bank][0]].cents) for pair in swappable(case) for bank in pair}
        assert len(groups) >= 2, f"case {n} has fewer than two tie groups"


def compatible(bank: ledger.Bank, entry: ledger.Entry) -> bool:
    """What a careful reader can tell from the texts: the same counterparty, or the processor or channel
    the bank's text names and the entry says paid it."""
    return bank.party == entry.party or (entry.via is not None and bank.party == entry.via)


def canonical(case: ledger.Case, matches, alone) -> tuple:
    pairs = Counter((item_key(case, b), item_key(case, e)) for b, paid in matches for e in paid)
    return frozenset(pairs.items()), frozenset(Counter(item_key(case, item) for item in alone).items())


def options_of(case: ledger.Case) -> dict[str, list[tuple[str, ...]]]:
    """Each bank line's possible entry sets: one or two entries a careful reader could pair with it that the
    rules allow."""
    lines, entries, fees = rule_inputs(case)
    books = dict(case.entries)
    options = {}
    for bank, line in case.lines:
        near = [e for e in sorted(books) if compatible(line, books[e])]
        fitting = [ids for size in (1, 2) for ids in combinations(near, size)]
        options[bank] = [
            ids for ids in fitting if not reconcile.problems({bank: lines[bank]}, {e: entries[e] for e in ids}, fees, [(bank, list(ids))], [], [])
        ]
    return options


def components(options: dict[str, list[tuple[str, ...]]]) -> list[list[str]]:
    """Bank lines grouped when their possible entries overlap: groups can be decided apart."""
    groups: list[tuple[set[str], set[str]]] = []
    for bank, sets in options.items():
        used = {e for ids in sets for e in ids}
        joined = [g for g in groups if g[1] & used]
        banks, entries = {bank}, set(used)
        for group in joined:
            banks |= group[0]
            entries |= group[1]
            groups.remove(group)
        groups.append((banks, entries))
    return [sorted(banks) for banks, _ in groups]


def maximal_reconciliations(banks: list[str], options) -> list[list[tuple[str, tuple[str, ...]]]]:
    """Every way to give each bank line one of its options or none, using no entry twice, where no line left
    without one could still take an option of unused entries."""
    found = []

    def walk(index: int, used: frozenset, chosen: list) -> None:
        if index == len(banks):
            taken = dict(chosen)
            if not any(set(ids).isdisjoint(used) for bank in banks if bank not in taken for ids in options[bank]):
                found.append(chosen)
            return
        for ids in options[banks[index]]:
            if used.isdisjoint(ids):
                walk(index + 1, used | set(ids), chosen + [(banks[index], ids)])
        walk(index + 1, used, chosen)

    walk(0, frozenset(), [])
    return found


def test_the_true_matching_is_the_only_one_up_to_interchangeable_items() -> None:
    """A careful reader (who matches only what the texts allow and the rules permit, and leaves nothing
    unmatched that could be matched) reaches the truth, or a reconciliation the verifier scores the same."""
    for n in ALL:
        case = ledger.generate(n)
        options = options_of(case)
        assert sum(any(len(ids) == 2 for ids in sets) for sets in options.values()) == 1, f"case {n}: one split candidate"
        truth = dict(case.matches)
        for banks in components(options):
            entries = sorted({e for bank in banks for ids in options[bank] for e in ids})
            expected_matches = [(bank, truth[bank]) for bank in banks if bank in truth]
            expected_alone = [bank for bank in banks if bank not in truth]
            expected_alone += [e for e in entries if not any(e in truth[bank] for bank in banks if bank in truth)]
            expected = canonical(case, expected_matches, expected_alone)
            seen = set()
            for chosen in maximal_reconciliations(banks, options):
                used = {e for _bank, ids in chosen for e in ids}
                alone = [bank for bank in banks if bank not in dict(chosen)] + [e for e in entries if e not in used]
                seen.add(canonical(case, chosen, alone))
            assert seen == {expected}, f"case {n}: bank lines {banks} have another defensible reconciliation"
        reachable = {e for sets in options.values() for ids in sets for e in ids}
        assert all(e not in reachable or e in {x for paid in truth.values() for x in paid} for e in case.unmatched_books)


def test_twins_are_interchangeable_and_occur() -> None:
    twins = 0
    for n in ALL:
        case = ledger.generate(n)
        keys = Counter(item_key(case, k)[1:] for k, _ in case.lines)
        repeated = [k for k, count in keys.items() if count > 1]
        assert len(repeated) <= 1 and all(keys[k] == 2 for k in repeated)
        for day, cents, party in repeated:
            twins += 1
            booked = Counter((e.day, e.cents, e.party) for _, e in case.entries if e.party == party)
            assert list(booked.values()) == [2], f"case {n}: a twin's two entries share one date and amount"
            assert all(e.cents == cents for _, e in case.entries if e.party == party)
    assert 250 <= twins <= 420, twins  # about a third of the cases


def test_ids_say_nothing_the_dates_do_not() -> None:
    # Ids are a drawn permutation: a bank line's number says nothing about its entry's (chance is about 1 in 14).
    same_number = total = 0
    for n in ALL:
        for bank, paid in ledger.generate(n).matches:
            total += 1
            same_number += any(bank[1:] == entry[1:] for entry in paid)
    assert same_number / total < 0.12
