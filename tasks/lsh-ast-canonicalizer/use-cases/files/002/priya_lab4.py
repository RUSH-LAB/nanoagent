# lab4.py  (Priya)
# a tiny bank: open, deposit, withdraw

from dataclasses import dataclass

FEE = 1.5
accounts = {}


def ledger():
    entries = 0

    def record(name, amount=0.0):
        nonlocal entries
        entries += 1
        return f"{entries:>3} {name:<8} {amount:>9.2f}"

    return record


def run(commands):
    for line in commands:
        apply(line.split())
    return summary() if has_accounts() else report_empty()


@dataclass
class Account:
    owner: str
    balance: float = 0.0
    FEE = 0.0

    def withdraw(self, amount):
        cost = amount + FEE
        if cost > self.balance:
            raise ValueError(f"€{cost:.2f} is more than {self.owner} has")
        self.balance -= cost
        return cost


def apply(words):
    global total_fees, opened
    # each command is: type name [amount]
    type, name, *rest = words
    if type == "open":
        accounts[name] = Account(owner=name)
        opened += 1
    elif type == "deposit":
        accounts[name].balance += float(rest[0])
    elif type == "withdraw":
        try:
            paid = accounts[name].withdraw(float(rest[0]))
            total_fees = total_fees + paid - float(rest[0])
        except ValueError as error:
            print("refused:", error)


def summary(sort=True):
    record = ledger()
    names = sorted(accounts) if sort else list(accounts)
    for name in names:
        print(record(name, amount=accounts[name].balance))
    richest = max(names, key=lambda name, accounts=accounts: accounts[name].balance)
    if any((low := name) for name in names if accounts[name].balance < 10):
        print("low balance:", low)
    print(f"richest: {richest}, opened: {opened}, fees: {total_fees:.2f}")
    return [name for name in names if accounts[name].balance > 0]


def has_accounts():
    return len(accounts) > 0


def report_empty():
    print("no accounts")
    return []


opened = 0
total_fees = 0.0
if __name__ == "__main__":
    run(["open ann", "open bo", "deposit ann 100", "withdraw ann 30", "withdraw bo 5", "deposit bo 8"])
