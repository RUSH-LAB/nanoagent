"""The five cases' shared solver (copied into tasks/expense-settler/verifiers/settle.py): reads a group's expense sheet,
computes every balance and the fewest payments with the student's checks.py, builds one plan of that many payments,
and checks the final reply's payments."""

import csv
import json
import re
from pathlib import Path
from types import SimpleNamespace

from checks import balances, minimum

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
LINE = re.compile(r"(\S+) pays (\S+) (\d+)\.(\d\d)")


def cents(text):
    sign = -1 if text.strip().startswith("-") else 1
    whole, _, part = text.strip().lstrip("-").replace(",", "").partition(".")
    return sign * (int(whole) * 100 + int((part + "00")[:2]))


def expense(paid_by, amount, split):
    """One expense: amount in dollars as text, split as 'Ana, Ben x2, ...' (a share of 1 unless 'xN' follows)."""
    shares = []
    for part in split.split(","):
        name, _, weight = part.strip().partition(" x")
        shares.append(SimpleNamespace(member=name, weight=int(weight or 1)))
    return SimpleNamespace(paid_by=paid_by, amount_cents=cents(amount), shares=shares)


def sheet(case):
    with open(FILES / case / "expenses.csv", encoding="utf-8-sig", newline="") as file:
        return [expense(row["Paid by"], row["Amount"], row["Split between"]) for row in csv.DictReader(file)]


def owed(expenses):
    members = list(dict.fromkeys(name for e in expenses for name in [e.paid_by, *(s.member for s in e.shares)]))
    return balances(members, expenses)


def plan(owing):
    """One settlement with the fewest payments: the most groups that each add to 0, each settled by its member who owes
    most paying its member who is owed most (ties by name) until it is even."""
    names = sorted(name for name, value in owing.items() if value)
    count = len(names)
    sums, most = [0] * (1 << count), [0] * (1 << count)
    for mask in range(1, 1 << count):
        low = (mask & -mask).bit_length() - 1
        sums[mask] = sums[mask & (mask - 1)] + owing[names[low]]
        most[mask] = max(most[mask & ~(1 << k)] for k in range(count) if mask >> k & 1) + (sums[mask] == 0)
    groups, mask = [], (1 << count) - 1
    while mask:
        # The smallest zero-sum group inside mask that leaves a best split of the rest.
        sub = next(s for s in sorted(range(1, mask + 1), key=lambda s: (bin(s).count("1"), s))
                   if s & mask == s and sums[s] == 0 and most[mask & ~s] == most[mask] - 1)
        groups.append([names[k] for k in range(count) if sub >> k & 1])
        mask &= ~sub
    lines = []
    for group in groups:
        left = {name: owing[name] for name in group}
        while any(left.values()):
            payer = min(sorted(left), key=lambda n: left[n])
            payee = max(sorted(left), key=lambda n: left[n])
            amount = min(-left[payer], left[payee])
            left[payer] += amount
            left[payee] -= amount
            lines.append(f"{payer} pays {payee} {amount // 100}.{amount % 100:02d}")
    assert len(lines) == minimum(list(owing.values()))
    return lines or ["none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, owing):
    """Right when the payments bring every balance in owing to exactly 0 with the fewest payments possible."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    fewest = minimum(list(owing.values()))
    if lines == ["none"]:
        if fewest:
            return {"correct": False, "reason": f"the answer {lines!r} says nobody owes, but {fewest} payments are needed"}
        return {"correct": True, "reason": "nobody owes anything"}
    left = dict(owing)
    for line in lines:
        match = LINE.fullmatch(line)
        if not match:
            return {"correct": False, "reason": f"{line!r} is not '<payer> pays <payee> <amount>'"}
        payer, payee, amount = match[1], match[2], int(match[3]) * 100 + int(match[4])
        if payer not in left or payee not in left or payer == payee or amount < 1:
            return {"correct": False, "reason": f"{line!r} is not a payment between two members of the group"}
        left[payer] += amount
        left[payee] -= amount
    if any(left.values()):
        off = ", ".join(f"{name} {value / 100:+.2f}" for name, value in left.items() if value)
        return {"correct": False, "reason": f"the payments {lines!r} leave {off}"}
    if len(lines) != fewest:
        return {"correct": False, "reason": f"the {len(lines)} payments {lines!r} settle the group, but {fewest} are enough"}
    return {"correct": True, "reason": f"{len(lines)} payments settle the group, the fewest possible"}
