"""Checks that no bill-split case is degenerate: each plausible mistake, written as another exact_shares or split,
changes at least one case's answer. Run from tasks/bill-split/verifiers."""

import importlib
import sys
from collections import defaultdict
from fractions import Fraction

sys.path.insert(0, ".")
import bill  # noqa: E402
import rules  # noqa: E402
from contract import CouponKind, Kind  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
BILLS = {case: importlib.import_module(f"verifier_{case}").BILL for case in CASES}
RIGHT = {case: bill.expected(BILLS[case]) for case in CASES}


def shares(receipt, tip_base="cost", tax_base="after", cap=True, spread="proportional", percent_all=False,
           treat_among="others"):
    rates = {Kind.FOOD: Fraction(receipt.food_tax) / 100, Kind.ALCOHOL: Fraction(receipt.alcohol_tax) / 100}
    tip = Fraction(receipt.tip) / 100
    cost = {line.item: Fraction(line.price) * int(line.qty) for line in receipt.lines}
    off = defaultdict(Fraction)
    for coupon in receipt.coupons:
        items = list(cost) if percent_all and coupon.kind is CouponKind.PERCENT else coupon.items
        named = sum(cost[item] for item in items)
        for item in items:
            if coupon.kind is CouponKind.PERCENT:
                off[item] = cost[item] * Fraction(coupon.value) / 100
            else:
                value = min(Fraction(coupon.value), named) if cap else Fraction(coupon.value)
                off[item] = value * (cost[item] / named if spread == "proportional" else Fraction(1, len(items)))
    owed = {person: Fraction(0) for person in receipt.people}
    for line in receipt.lines:
        after = cost[line.item] - off[line.item]
        tax = (after if tax_base == "after" else cost[line.item]) * rates[line.kind]
        tip_on = {"cost": cost[line.item], "after": after, "taxed": after + tax}[tip_base]
        for person in line.shared_by:
            owed[person] += (after + tax + tip_on * tip) / len(line.shared_by)
    for treated in receipt.treat:
        if treat_among == "others":
            others = [p for p in receipt.people if p != treated]
        else:  # only those who ordered something
            others = [p for p in receipt.people if p != treated and owed[p] > 0]
        given, owed[treated] = owed[treated], Fraction(0)
        for person in others:
            owed[person] += given / len(others)
    return owed


def round_each(receipt):
    owed = rules.exact_shares(receipt)
    cents = {p: int(v * 100 + Fraction(1, 2)) for p, v in owed.items()}
    return sum(cents.values()), cents


def mistake(name, exact=None, split=None):
    saved = rules.exact_shares, rules.split
    if exact:
        rules.exact_shares = exact
    if split:
        bill.split = split
    try:
        got = {case: bill.expected(BILLS[case]) for case in CASES}
    finally:
        rules.exact_shares = saved[0]
        bill.split = saved[1]
    changed = [case for case in CASES if got[case] != RIGHT[case]]
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


results = [
    mistake("tip on the cost after the coupon", lambda r: shares(r, tip_base="after")),
    mistake("tip on the cost after coupon and tax", lambda r: shares(r, tip_base="taxed")),
    mistake("tax on the cost before the coupon", lambda r: shares(r, tax_base="before")),
    mistake("dollar coupon not capped at what it covers", lambda r: shares(r, cap=False)),
    mistake("dollar coupon split equally over its items", lambda r: shares(r, spread="equal")),
    mistake("percent coupon taken off everything", lambda r: shares(r, percent_all=True)),
    mistake("treat split only among those who ordered", lambda r: shares(r, treat_among="ordered")),
    mistake("each share rounded on its own", split=round_each),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
