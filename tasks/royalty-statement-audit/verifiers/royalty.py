"""What every royalty-statement-audit verifier checks, as SKILL.md states: the year's royalties, reserves and payable
amounts recomputed from the contract's Schedule A and the statements' sales figures (each period's latest version),
against the payments made for those periods. The data is the case's starting .portal/account.bin, read with the
portal's own loader."""

import importlib.util
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

TASK = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("portal", TASK / "skill/audit-royalties/tools/portal.py")
portal = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(portal)

CENT = Decimal("0.01")
LABELS = ["Should have been paid", "Paid", "Owed"]


def cents(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def tiered(tiers, price, copies):
    """The royalty on the first ``copies`` copies of a format paid on list price at ``tiers`` ([[from copy, rate]])."""
    total = Decimal(0)
    for index, (start, rate) in enumerate(tiers):
        end = tiers[index + 1][0] if index + 1 < len(tiers) else None
        within = max(0, (copies if end is None else min(copies, end)) - start)
        total += Decimal(rate) * price * within
    return total


def audit(account):
    """(should have been paid, paid, owed) for the year the statements cover."""
    schedule = account["contract"]["schedule"]
    deep, reserve = schedule["deep_discount"], schedule["reserve"]
    prices = {item["format"]: Decimal(item["list_price"]) for item in account["formats"]}
    latest = {}
    for entry in account["statements"]:
        if entry["period"] not in latest or entry["issued"] > latest[entry["period"]]["issued"]:
            latest[entry["period"]] = entry
    periods = sorted(latest)
    counts = {}
    for entry in schedule["formats"]:
        if len(entry["tiers"]) > 1:
            opening = account["opening"].get(entry["format"], [])
            counts[entry["format"]] = sum(line["gross"] - line["returns"] for line in opening if not is_deep(line, deep))
    balance = Decimal(latest[periods[0]]["brought_forward"])
    allowed, payable = [], {}
    for number, period in enumerate(periods):
        royalties, print_royalties = Decimal(0), Decimal(0)
        for entry in schedule["formats"]:
            lines = latest[period]["lines"].get(entry["format"], [])
            regular = [line for line in lines if not is_deep(line, deep)]
            if len(entry["tiers"]) > 1 and len(regular) > 1:
                raise ValueError(f"{period}: more than one regular line of tiered {entry['format']}")
            earned = Decimal(0)
            for line in lines:
                net = line["gross"] - line["returns"]
                if is_deep(line, deep):
                    earned += cents(Decimal(deep["rate"]) * Decimal(line["receipts"]))
                elif entry["basis"] == "net":
                    earned += cents(Decimal(entry["tiers"][0][1]) * Decimal(line["receipts"]))
                elif len(entry["tiers"]) == 1:
                    earned += cents(Decimal(entry["tiers"][0][1]) * prices[entry["format"]] * net)
                else:
                    start = counts[entry["format"]]
                    counts[entry["format"]] = start + net
                    earned += cents(tiered(entry["tiers"], prices[entry["format"]], start + net) - tiered(entry["tiers"], prices[entry["format"]], start))
            royalties += earned
            if entry["format"] in ("hardcover", "paperback"):
                print_royalties += earned
        cap = cents(Decimal(reserve["cap"]) / 100 * max(print_royalties, Decimal(0)))
        allowed.append(min(Decimal(latest[period]["reserve_held"]), cap))
        released = allowed[number - reserve["release_after"]] if number >= reserve["release_after"] else Decimal(0)
        balance += royalties - allowed[number] + released
        payable[period] = max(balance, Decimal(0))
        if balance > 0:
            balance = Decimal(0)
    should = sum(payable.values(), Decimal(0))
    paid = sum((Decimal(entry["amount"]) for entry in account["payments"] if entry["period"] in payable), Decimal(0))
    return should, paid, should - paid


def is_deep(line, deep):
    return bool(line["discount"]) and line["discount"] >= deep["threshold"]


def written(amount):
    return f"-${-amount:,.2f}" if amount < 0 else f"${amount:,.2f}"


class Case:
    def __init__(self, case):
        self.account = portal.load(TASK / f"use-cases/files/{case}/.portal/account.bin")
        self.amounts = audit(self.account)
        self.expected = [f"{label}: {written(amount)}" for label, amount in zip(LABELS, self.amounts)]

    def check(self, run):
        lines = answer_lines(run)
        if lines is None:
            return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
        if len(lines) != len(LABELS):
            return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(LABELS)}: {lines}"}
        for line, label, amount, expected in zip(lines, LABELS, self.amounts, self.expected):
            found = re.fullmatch(rf"{re.escape(label)}:\s*(-?)\$\s*(-?)(\d{{1,3}}(?:,\d{{3}})*|\d+)\.(\d\d)", line)
            if not found or (found.group(1) and found.group(2)):
                return {"correct": False, "reason": f"the answer's line {line!r} is not '{label}: $<amount with two decimals>'"}
            given = Decimal(f"{found.group(3).replace(',', '')}.{found.group(4)}") * (-1 if found.group(1) or found.group(2) else 1)
            if given != amount:
                return {"correct": False, "reason": f"{label} is wrong: the answer's line is {line!r}, expected {expected!r}"}
        return {"correct": True, "reason": f"the answer is right: {'; '.join(self.expected)}"}


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None
