"""Writes case 002's three lab 4 submissions: Maria's, Kevin's (hers with other names, comments and quotes) and
Priya's (hers with the functions in another order and her own comments). Usage: python lab4.py <task folder>."""

import re
import sys
from pathlib import Path

OUT = Path(sys.argv[1]) / "use-cases/files/002"

HEADER = {
    "maria": "# Lab 4: bank accounts\n# Maria Lopez\n",
    "kevin": '"""Lab 4 - accounts. Kevin Park"""\n',
    "priya": "# lab4.py  (Priya)\n# a tiny bank: open, deposit, withdraw\n",
}

TOP = '''
from dataclasses import dataclass, field

FEE = 1.50  # charged on every withdrawal
MINIMUM = 10.0
accounts = {}
history = []
'''

PARTS = {
    "run": '''
def run(commands):
    global total_fees, opened
    opened = 0
    total_fees = 0.0
    for line in commands:
        apply(line.split())
    if accounts:
        summary()
    else:
        print("no accounts yet")
''',
    "account": '''
@dataclass
class Account:
    owner: str
    balance: float = 0.0
    history: list = field(default_factory=list)

    def withdraw(self, amount):
        cost = amount + FEE
        if cost > self.balance:
            raise ValueError(f"{self.owner} only has €{self.balance:.2f}, needs €{cost:.2f}")
        self.balance -= cost
        history.append(("withdraw", self.owner, amount))
        return cost
''',
    "apply": '''
def apply(words):
    global total_fees, opened
    # command format: type name [amount]
    type, name, *rest = words
    if type == "open":
        balance = float(rest[0]) if rest else 0.0
        accounts[name] = Account(owner=name, balance=balance)
        opened += 1
    elif type == "deposit":
        accounts[name].balance += float(rest[0])
        history.append(("deposit", name, float(rest[0])))
    elif type == "withdraw":
        try:
            paid = accounts[name].withdraw(float(rest[0]))
            total_fees += paid - float(rest[0])
        except ValueError as error:
            print("refused:", error)
    else:
        print("unknown command:", type)
''',
    "numbering": '''
def numbering():
    count = 0

    def next_number():
        nonlocal count
        count += 1
        return count

    return next_number
''',
    "summary": '''
def summary(accounts=accounts):
    number = numbering()
    names = sorted(accounts)
    for name in names:
        print(f"{number():>3} {name:<8} {accounts[name].balance:>9.2f}")
    richest = max(names, key=lambda name: accounts[name].balance)
    if any((poor := name) for name in names if accounts[name].balance < MINIMUM):
        print("below the minimum:", poor)
    print(f"richest: {richest}, opened: {opened}, fees: {total_fees:.2f}, {len(history)} transactions")
''',
    "main": '''
if __name__ == "__main__":
    run(["open ann 20", "open bo", "deposit ann 80", "withdraw ann 30", "withdraw bo 5", "deposit bo 8"])
''',
}

ORDER = {"maria": ["run", "account", "apply", "numbering", "summary"], "kevin": ["run", "account", "apply", "numbering", "summary"],
         "priya": ["numbering", "account", "run", "summary", "apply"]}

KEVIN = {"run": "process", "commands": "cmds", "line": "cmd", "apply": "handle", "words": "parts", "name": "who",
         "rest": "args", "total_fees": "fees", "opened": "num_open", "accounts": "book", "history": "log",
         "FEE": "CHARGE", "MINIMUM": "MIN_BALANCE", "amount": "amt", "cost": "due", "paid": "charged", "error": "err",
         "numbering": "counter", "count": "n", "next_number": "next_n", "summary": "show_all", "number": "num",
         "names": "people", "richest": "top", "poor": "low"}
KEVIN_TEXT = {"# charged on every withdrawal": "# fee per withdrawal", "# command format: type name [amount]": "# e.g. 'deposit ann 50'",
              '"no accounts yet"': '"nothing to show"', '"refused:"': '"error:"', '"unknown command:"': '"bad command:"',
              '"below the minimum:"': '"low balance:"'}
PRIYA_TEXT = {"# charged on every withdrawal": "# withdrawal fee in euros", "# command format: type name [amount]": "",
              '"no accounts yet"': "'no accounts'", '"refused:"': "'refused:'"}


def kevin(text):
    for old, new in KEVIN_TEXT.items():
        text = text.replace(old, new)
    # rename whole words outside strings and comments (no f-string text here holds a renamed word except in braces)
    out = []
    for line in text.splitlines(keepends=True):
        code, hash_, comment = line.partition("  #") if "  #" in line else (line, "", "")
        if code.lstrip().startswith("#"):
            out.append(line)
            continue
        code = re.sub(r"\b(" + "|".join(sorted(KEVIN, key=len, reverse=True)) + r")\b", lambda m: KEVIN[m.group(1)], code)
        code = code.replace("only has", "only has").replace('"', "'")
        out.append(code + hash_ + comment)
    return "".join(out)


for who in ("maria", "kevin", "priya"):
    body = TOP + "".join("\n" + PARTS[p] for p in ORDER[who]) + "\n" + PARTS["main"]
    if who == "kevin":
        body = kevin(body)
    if who == "priya":
        for old, new in PRIYA_TEXT.items():
            body = body.replace(old, new) if old.startswith('"') or new else body.replace("    " + old + "\n", "")
    (OUT / f"{who}_lab4.py").write_text(HEADER[who] + body, encoding="utf-8")
print("ok")
