"""Builds tasks/expense-settler from the student's groups. Run from the worktree: python3 gen.py

Copies the student's verifier/checks.py (the money rules and the fewest payments) unchanged and settle.py beside it,
writes each case's expense sheet as the group keeps it (expenses.csv; the dinner case is told in the message), the use
cases and verifiers, and checks that every plausible mistake changes some case's answer."""

import csv
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/expense-settler"
OUT = Path.cwd() / "tasks/expense-settler"
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/checks.py", OUT / "verifiers/checks.py")
shutil.copy(HERE / "settle.py", OUT / "verifiers/settle.py")
sys.path.insert(0, str(OUT / "verifiers"))
import checks  # noqa: E402
import settle  # noqa: E402

PROMPTS = {
    "001": ("trip", "We're back from the beach trip and everyone logged what they paid in our shared sheet, which I "
            "exported and attached. Who needs to pay whom so we're all square? We'd like as few transfers as "
            "possible, nobody wants six Venmo requests."),
    "002": ("roommates", "Month end again. Our house expenses are attached, the four of us split most things "
            "evenly but not everything. Can you work out the payments to settle up?"),
    "003": ("refund", "Our concert weekend spreadsheet is attached. A couple of things got refunded "
            "afterwards and Rae and Uma put those in as negative amounts. What does everyone owe, and to whom?"),
    "004": ("club", "I'm the treasurer for our volleyball club and the season's shared costs are in the attached sheet. "
            "Please figure out the smallest set of payments that settles everybody so I can send them out."),
    "005": ("dinner", "Quick one. Last night Eva paid 64.00 for dinner, her treat for Finn and Gus, so she isn't "
            "eating into it herself. Finn got the drinks for all three of us, 27.00. Gus paid 15.00 for dessert, "
            "which only he and Eva had. Then Finn paid 18.50 for the taxi home that he and Gus shared. How do we "
            "settle up?"),
}

# The student's weighted expenses cancel out in every group (Ben x2 on one, Dan x2 on another of the same amount), so
# splitting them equally would change no answer: the roommates' coffee beans, which Ana drinks most of, are split 2 to 1.
CHANGES = {("roommates", "e8"): {"description": "Coffee beans (Ana drinks most of it)",
                                 "shares": [{"member": "Ana", "weight": 2}, {"member": "Dan", "weight": 1}]}}


def group_data(group):
    data = json.loads((SUB / f"src/plugin/data/{group}.json").read_text(encoding="utf-8"))
    data["expenses"] = [{**e, **CHANGES.get((group, e["id"]), {})} for e in data["expenses"]]
    return data


VERIFIER = '''"""Use case {n} of expense-settler: the student's group {group}."""

from settle import check as check_payments
from settle import owed, plan, {reader}

{facts}OWED = owed({expenses})
EXPECTED = plan(OWED)


def check(run):
    return check_payments(run, OWED)
'''


def dollars(value):
    return f"{'-' if value < 0 else ''}{abs(value) // 100}.{abs(value) % 100:02d}"


def split(expense):
    return ", ".join(s["member"] + (f" x{s['weight']}" if s["weight"] > 1 else "") for s in expense["shares"])


for n, (group, prompt) in PROMPTS.items():
    data = group_data(group)
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py"}
    if group == "dinner":
        rows = [(e["paid_by"], dollars(e["amount_cents"]), split(e)) for e in data["expenses"]]
        facts = ("# The expenses the message tells: who paid, the amount, and who shares it.\n"
                 f"EXPENSES = [expense(*row) for row in {rows!r}]\n")
        text = VERIFIER.format(n=n, group=group, reader="expense", facts=facts, expenses="EXPENSES")
    else:
        folder = OUT / "use-cases/files" / n
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / "expenses.csv", "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(["Expense", "Paid by", "Amount", "Split between"])
            for e in data["expenses"]:
                writer.writerow([e["description"], e["paid_by"], dollars(e["amount_cents"]), split(e)])
        case["files"] = {"expenses.csv": f"use-cases/files/{n}/expenses.csv"}
        text = VERIFIER.format(n=n, group=group, reader="sheet", facts="", expenses=f'sheet("{n}")')
    (OUT / f"verifiers/verifier_{n}.py").write_text(text, encoding="utf-8")
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")

# Each verifier's balances are the student's own for the group.
import importlib  # noqa: E402

verifiers = {n: importlib.import_module(f"verifier_{n}") for n in PROMPTS}
for n, (group, _) in PROMPTS.items():
    data = group_data(group)
    from types import SimpleNamespace as N  # noqa: E402

    student = checks.balances(data["members"], [N(paid_by=e["paid_by"], amount_cents=e["amount_cents"], shares=[
        N(**s) for s in e["shares"]]) for e in data["expenses"]])
    assert {k: v for k, v in student.items() if v} == {k: v for k, v in verifiers[n].OWED.items() if v}, n
    print(n, group, verifiers[n].EXPECTED)


# The plausible mistakes, each a different way of reading the sheet or settling it.
def misread(expenses, rule):
    out = []
    for e in expenses:
        total = sum(s.weight for s in e.shares)
        size = abs(e.amount_cents)
        if rule == "equal shares":
            parts = [size // len(e.shares)] * len(e.shares)
            for k in range(size - sum(parts)):
                parts[k] += 1
        else:
            parts = [size * s.weight // total for s in e.shares]
            rest = size - sum(parts)
            if rule == "leftover cents to the payer":
                parts = [p for p in parts]
                payer_share = [k for k, s in enumerate(e.shares) if s.member == e.paid_by]
                for _ in range(rest):
                    parts[payer_share[0] if payer_share else 0] += 1
            elif rule == "leftover cents to the last sharers":
                for k in range(rest):
                    parts[-1 - k] += 1
            elif rule == "rounded to the nearest cent":
                parts = [round(size * s.weight / total) for s in e.shares]
            else:  # refunds as costs
                for k in range(rest):
                    parts[k] += 1
        sign = -1 if e.amount_cents < 0 and rule != "refunds as costs" else 1
        out.append([(s.member, sign * p) for s, p in zip(e.shares, parts)] + [(e.paid_by, -sign * size)])
    owing = {}
    for rows in out:
        for member, value in rows:
            owing[member] = owing.get(member, 0) - value
    return owing


def greedy(owing):
    left, count = dict(owing), 0
    while any(left.values()):
        payer, payee = min(left, key=left.get), max(left, key=left.get)
        amount = min(-left[payer], left[payee])
        left[payer] += amount
        left[payee] -= amount
        count += 1
    return count


def expenses_of(n):
    module = verifiers[n]
    return module.EXPENSES if hasattr(module, "EXPENSES") else settle.sheet(n)


caught = {}
for rule in ("equal shares", "leftover cents to the payer", "leftover cents to the last sharers",
             "rounded to the nearest cent", "refunds as costs"):
    caught[rule] = [n for n in PROMPTS if {k: v for k, v in misread(expenses_of(n), rule).items() if v}
                    != {k: v for k, v in verifiers[n].OWED.items() if v}]
caught["the payer always takes a share"] = [n for n in PROMPTS if {k: v for k, v in settle.owed([N(
    paid_by=e.paid_by, amount_cents=e.amount_cents, shares=e.shares + [N(member=e.paid_by, weight=1)] * all(
        s.member != e.paid_by for s in e.shares)) for e in expenses_of(n)]).items() if v} != {
    k: v for k, v in verifiers[n].OWED.items() if v}]
caught["the biggest debtor pays the biggest creditor across the whole group"] = [
    n for n in PROMPTS if greedy(verifiers[n].OWED) != checks.minimum(list(verifiers[n].OWED.values()))]
for rule, cases in caught.items():
    print(f"{rule}: {cases}")
    assert cases, rule
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
