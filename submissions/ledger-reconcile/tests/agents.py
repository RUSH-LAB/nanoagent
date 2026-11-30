"""Answers that need no model, made from what the model is shown (the two read tools' JSON) and nothing
else: the rule baselines a model has to beat. Each returns (matches, unmatched_bank, unmatched_books)."""

from __future__ import annotations

import random
from datetime import date
from itertools import combinations


def cents(amount: float) -> int:
    return round(amount * 100)


def lag(line: dict, entry: dict) -> int:
    return date.fromisoformat(line["date"]).toordinal() - date.fromisoformat(entry["date"]).toordinal()


def fits(line: dict, entries: list[dict], fees: dict) -> bool:
    """Whether the rules allow ``line`` to pay ``entries``: every lag 0 to 3 days, the amount after any fee."""
    if not all(0 <= lag(line, entry) <= 3 for entry in entries):
        return False
    if line["processor"] is None:
        return sum(cents(entry["amount"]) for entry in entries) == cents(line["amount"])
    points, fixed = fees[line["processor"]]
    total = 0
    for entry in entries:
        gross = cents(entry["amount"])
        total += gross - ((gross * points + 5000) // 10000 + fixed)
    return total == cents(line["amount"])


def fee_table(shown_statement: dict) -> dict:
    return {rule["processor"]: (round(rule["percent"] * 100), cents(rule["fixed"])) for rule in shown_statement["fee_rules"]}


def by_amount_and_date(shown_statement: dict, shown_books: dict, choose) -> tuple[list, list, list]:
    """Walk the statement in date order; give each bank line an unused entry the rules allow (``choose``
    picks among several), else an unused pair of entries while no split is used, else leave it unmatched.
    Descriptors, memos and vendors are never read."""
    fees = fee_table(shown_statement)
    free = list(shown_books["entries"])
    matches, unmatched_bank, split = [], [], False
    for line in shown_statement["lines"]:
        singles = [entry for entry in free if fits(line, [entry], fees)]
        if singles:
            picked = [choose(line, singles)]
        elif not split:
            pairs = [list(pair) for pair in combinations(free, 2) if fits(line, list(pair), fees)]
            picked = pairs[0] if pairs else []
            split = bool(pairs)
        else:
            picked = []
        if picked:
            matches.append((line["id"], sorted(entry["id"] for entry in picked)))
            free = [entry for entry in free if entry not in picked]
        else:
            unmatched_bank.append(line["id"])
    return matches, unmatched_bank, [entry["id"] for entry in free]


def greedy(shown_statement: dict, shown_books: dict) -> tuple[list, list, list]:
    """The closest date wins, then the lowest id: a bookkeeping tool's auto-match."""
    return by_amount_and_date(shown_statement, shown_books, lambda line, options: min(options, key=lambda e: (lag(line, e), e["id"])))


def random_fit(shown_statement: dict, shown_books: dict, rng: random.Random) -> tuple[list, list, list]:
    """Any entry the rules allow, at random."""
    return by_amount_and_date(shown_statement, shown_books, lambda line, options: rng.choice(options))


def all_unmatched(shown_statement: dict, shown_books: dict) -> tuple[list, list, list]:
    return [], [line["id"] for line in shown_statement["lines"]], [entry["id"] for entry in shown_books["entries"]]
