"""Trivial agents, a rule baseline that never reads a descriptor, and naive verifiers, on many cases.

An agent that does not read who each line is with must score clearly below 1 here. The naive verifiers
are what a quick check would use: exact ids against the key, per-item accuracy, or the rules alone.
"""

from __future__ import annotations

import random
from pathlib import Path
from statistics import mean

import agents
from conftest import key, plain_case, run, truth

from plugin import ledger

CASES = range(0, ledger.CASES, 4)  # 250 cases


def scores(tmp_path: Path, agent) -> list[dict]:
    out = []
    for case in CASES:
        shown, books = plain_case(case, tmp_path)
        out.append(run(tmp_path, case, agent(case, shown, books)))
    return out


def test_the_oracle_scores_one_and_leaving_everything_unmatched_zero(tmp_path: Path) -> None:
    assert {v["score"] for v in scores(tmp_path, lambda case, s, b: truth(key(tmp_path, case)))} == {1.0}
    assert {v["score"] for v in scores(tmp_path, lambda case, s, b: agents.all_unmatched(s, b))} == {0.0}


def test_matching_by_amount_and_date_alone_is_clearly_below_one(tmp_path: Path) -> None:
    greedy = scores(tmp_path, lambda case, s, b: agents.greedy(s, b))
    mean_score = mean(v["score"] for v in greedy)
    exact = sum(v["valid"] for v in greedy) / len(greedy)
    assert 0.7 < mean_score < 0.88, mean_score  # about 0.81 over all 1,000 cases
    assert exact < 0.3, exact  # about 1 case in 6 comes out exactly right
    assert all(v["details"]["constraints"][-3]["ok"] for v in greedy), "the baseline always keeps the rules"


def test_random_matching_within_the_rules_is_no_better(tmp_path: Path) -> None:
    rng = random.Random(580)
    picked = scores(tmp_path, lambda case, s, b: agents.random_fit(s, b, rng))
    assert mean(v["score"] for v in picked) < 0.88
    assert sum(v["valid"] for v in picked) / len(picked) < 0.3


def test_answers_that_break_the_rules_score_zero(tmp_path: Path) -> None:
    # Pairing every bank line with the entry of the same number: refused by the tool, so never saved.
    from conftest import save_input

    from plugin.tools import save_reconciliation

    refused = 0
    for case in CASES:
        shown, books = plain_case(case, tmp_path)
        entries = {entry["id"] for entry in books["entries"]}
        matches = [(line["id"], ["e" + line["id"][1:]]) for line in shown["lines"] if "e" + line["id"][1:] in entries]
        used = {e for _, paid in matches for e in paid}
        try:
            save_reconciliation(save_input(case, matches, [], sorted(entries - used)), tmp_path)
        except ValueError:
            refused += 1
    assert refused == len(CASES)


def naive_exact_ids(reference, answer) -> float:
    """Share of bank lines whose entries are exactly the key's, by id: blind to interchangeable items."""
    truth_matches = {bank: sorted(entries) for bank, entries in truth(reference)[0]}
    given = {bank: sorted(entries) for bank, entries in answer[0]}
    lines = [line.id for line in reference.lines]
    return mean(truth_matches.get(bank) == given.get(bank) for bank in lines)


def naive_item_accuracy(reference, answer) -> float:
    """Share of all items labelled the way the key labels them (matched or not): rewards doing nothing."""
    matched_truth = {i for bank, entries in truth(reference)[0] for i in [bank, *entries]}
    matched_given = {i for bank, entries in answer[0] for i in [bank, *entries]}
    items = [line.id for line in reference.lines] + [entry.id for entry in reference.entries]
    return mean((i in matched_truth) == (i in matched_given) for i in items)


def test_naive_verifiers_reward_the_wrong_answers(tmp_path: Path) -> None:
    from test_verifier import twin_case

    # Exact ids would mark a right answer with its twins swapped as wrong.
    case = twin_case()
    reference = key(tmp_path, case)
    matches, unmatched_bank, unmatched_books = truth(reference)
    generated = ledger.generate(case)
    lines = dict(generated.lines)
    twins = [b for b, line in generated.lines if sum((x.day, x.cents, x.party) == (line.day, line.cents, line.party) for x in lines.values()) == 2]
    paid = dict(matches)
    swapped = [(b, e) for b, e in matches if b not in twins] + [(twins[0], paid[twins[1]]), (twins[1], paid[twins[0]])]
    assert naive_exact_ids(reference, (swapped, unmatched_bank, unmatched_books)) < 1.0
    assert run(tmp_path, case, (swapped, unmatched_bank, unmatched_books))["score"] == 1.0

    # Per-item accuracy gives leaving everything unmatched credit; ours gives 0.
    nothing = [naive_item_accuracy(key(tmp_path, c), agents.all_unmatched(*plain_case(c, tmp_path))) for c in CASES]
    assert 0.05 < mean(nothing) < 0.3

    # The rules alone (what save_reconciliation checks) pass every greedy answer: they cannot grade judgment.
    from plugin.reconcile import problems
    from plugin.tools import rule_inputs

    for c in list(CASES)[:50]:
        answer = agents.greedy(*plain_case(c, tmp_path))
        assert problems(*rule_inputs(ledger.generate(c)), *answer) == []
