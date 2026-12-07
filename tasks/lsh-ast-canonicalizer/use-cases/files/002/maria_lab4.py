# Lab 4: bank accounts
# Maria Lopez

from dataclasses import dataclass, field

FEE = 1.50  # charged on every withdrawal
MINIMUM = 10.0
accounts = {}
history = []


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


def numbering():
    count = 0

    def next_number():
        nonlocal count
        count += 1
        return count

    return next_number


def summary(accounts=accounts):
    number = numbering()
    names = sorted(accounts)
    for name in names:
        print(f"{number():>3} {name:<8} {accounts[name].balance:>9.2f}")
    richest = max(names, key=lambda name: accounts[name].balance)
    if any((poor := name) for name in names if accounts[name].balance < MINIMUM):
        print("below the minimum:", poor)
    print(f"richest: {richest}, opened: {opened}, fees: {total_fees:.2f}, {len(history)} transactions")


if __name__ == "__main__":
    run(["open ann 20", "open bo", "deposit ann 80", "withdraw ann 30", "withdraw bo 5", "deposit bo 8"])
