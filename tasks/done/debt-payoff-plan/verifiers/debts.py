"""What every debt-payoff-plan verifier shares: the debts read from the case's own list, the month-by-month plan the
skill states, its answer lines, and the reply checked against them."""

import csv
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
MAX_MONTHS = 600


def number(text):
    """A spreadsheet cell such as '$4,250.18', '22.99%' or '95' as a Decimal."""
    return Decimal(re.sub(r"[$,%\s]", "", text))


def cents(text):
    value = number(text) * 100
    if value != value.to_integral_value():
        raise ValueError(f"{text!r} is not a whole number of cents")
    return int(value)


def read_debts(path, name, balance, apr, minimum):
    """The debts of the list at path, given its column headings: (name, balance cents, APR, minimum cents) in list
    order, leaving out a totals row and debts with a zero balance."""
    with open(FILES / path, newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    debts = []
    for row in rows:
        label = row[name].strip()
        if label.lower().startswith("total") or cents(row[balance]) == 0:
            continue
        debts.append((label, cents(row[balance]), number(row[apr]), cents(row[minimum])))
    return debts


def money(amount):
    return f"${amount // 100:,}.{amount % 100:02d}"


def plan(debts, monthly_cents, method="avalanche"):
    """The answer lines for paying debts with monthly_cents a month by method (avalanche or snowball)."""
    if monthly_cents < sum(debt[3] for debt in debts):
        return ["Months to debt-free: not possible", "Total interest: n/a"]
    order = list(range(len(debts)))
    if method == "avalanche":
        order.sort(key=lambda i: (-debts[i][2], debts[i][1], i))
    elif method == "snowball":
        order.sort(key=lambda i: (debts[i][1], -debts[i][2], i))
    else:
        raise ValueError(f"unknown method {method!r}")
    balances = [debt[1] for debt in debts]
    paid_in = {}
    interest = 0
    month = 0
    while len(paid_in) < len(debts):
        if month == MAX_MONTHS:
            return ["Months to debt-free: never", "Total interest: n/a"]
        month += 1
        open_debts = [i for i in order if i not in paid_in]
        for i in open_debts:
            charge = int((balances[i] * debts[i][2] / 1200).quantize(Decimal(1), rounding=ROUND_HALF_UP))
            balances[i] += charge
            interest += charge
        left = monthly_cents
        for i in open_debts:
            payment = min(debts[i][3], balances[i])
            balances[i] -= payment
            left -= payment
        for i in open_debts:
            payment = min(left, balances[i])
            balances[i] -= payment
            left -= payment
        for i in open_debts:
            if balances[i] == 0:
                paid_in[i] = month
    finished = sorted(paid_in, key=lambda i: (paid_in[i], order.index(i)))
    return [f"Months to debt-free: {month}", f"Total interest: {money(interest)}",
            *(f"{debts[i][0]}: month {paid_in[i]}" for i in finished)]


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
