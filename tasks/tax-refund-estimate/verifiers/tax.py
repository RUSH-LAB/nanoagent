"""What every tax-refund-estimate verifier shares: the 2025 estimate the skill states, from the facts a prompt tells,
its answer lines, and the reply checked against them. Money is in whole cents."""

import json
import re
from pathlib import Path

STANDARD = {"single": 1575000, "joint": 3150000, "head": 2362500}
BRACKETS = {  # (threshold, rate in percent), each rate up to the next threshold
    "single": [(0, 10), (1192500, 12), (4847500, 22), (10335000, 24), (19730000, 32)],
    "joint": [(0, 10), (2385000, 12), (9695000, 22), (20670000, 24), (39460000, 32)],
    "head": [(0, 10), (1700000, 12), (6485000, 22), (10335000, 24), (19730000, 32)],
}
ZERO_LIMIT = {"single": 4835000, "joint": 9670000, "head": 6475000}
AGI_LIMIT = {"single": 20000000, "joint": 25000000, "head": 20000000}
SALT_CAP = 4000000
LOSS_LIMIT = 300000
CHILD_CREDIT = 220000
REFUNDABLE_PER_CHILD = 170000
EARNED_FLOOR = 250000


def percent(amount, rate):
    """rate percent of amount cents, rounded to the nearest cent, halves up (amount is never negative)."""
    return (amount * rate + 50) // 100


def ordinary_tax(income, status):
    tax = 0
    brackets = BRACKETS[status]
    for index, (threshold, rate) in enumerate(brackets):
        top = brackets[index + 1][0] if index + 1 < len(brackets) else None
        if income > threshold:
            tax += percent((income if top is None else min(income, top)) - threshold, rate)
    return tax


def money(amount):
    return f"${amount // 100:,}.{amount % 100:02d}"


def estimate(status, wages, withheld, interest=0, ordinary_dividends=0, qualified_dividends=0, short_term=0,
             long_term=0, children=0, mortgage_interest=0, charity=0, state_local_taxes=0):
    """The answer lines for one person's 2025 return; status is single, joint or head."""
    capital = max(short_term + long_term, -LOSS_LIMIT)
    agi = wages + interest + ordinary_dividends + capital
    if agi > AGI_LIMIT[status]:
        raise ValueError("this case is outside the estimate's scope")
    itemized = mortgage_interest + charity + min(state_local_taxes, SALT_CAP)
    kind, deduction = ("itemized", itemized) if itemized > STANDARD[status] else ("standard", STANDARD[status])
    taxable = max(agi - deduction, 0)
    surviving_long = long_term + min(short_term, 0)
    preferential = min(qualified_dividends + max(surviving_long, 0), taxable)
    ordinary = taxable - preferential
    at_fifteen = taxable - max(ordinary, min(ZERO_LIMIT[status], taxable))
    before_credits = ordinary_tax(ordinary, status) + percent(at_fifteen, 15)
    credit = CHILD_CREDIT * children
    used = min(credit, before_credits)
    refundable = min(credit - used, REFUNDABLE_PER_CHILD * children, percent(max(wages - EARNED_FLOOR, 0), 15))
    total = before_credits - used
    refund = withheld + refundable - total
    return [f"Adjusted gross income: {money(agi)}", f"Deduction: {money(deduction)} {kind}",
            f"Taxable income: {money(taxable)}", f"Tax before credits: {money(before_credits)}",
            f"Child tax credit used: {money(used)}", f"Refundable child credit: {money(refundable)}",
            f"Total tax: {money(total)}", f"Refund: {money(refund)}" if refund >= 0 else f"Amount owed: {money(-refund)}"]


def check_answer(run, expected_lines):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected_lines):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected_lines):
        return {"correct": False, "reason": f"the answer has an extra line {got[len(expected_lines)]!r}"}
    return {"correct": True, "reason": "every line matches"}
