"""Lab 4 - accounts. Kevin Park"""

from dataclasses import dataclass

CHARGE = 1.5
book = {}


def process(cmds):
    for cmd in cmds:
        handle(cmd.split())
    return show_all() if any_open() else show_none()


@dataclass
class Account:
    owner: str
    balance: float = 0.0
    CHARGE = 0.0

    def withdraw(self, amt):
        due = amt + CHARGE
        if due > self.balance:
            raise ValueError(f"€{due:.2f} is more than {self.owner} has")
        self.balance -= due
        return due


def handle(parts):
    global fees, count_open
    # each command is: type name [amount]
    type, who, *args = parts
    if type == 'open':
        book[who] = Account(owner=who)
        count_open += 1
    elif type == 'deposit':
        book[who].balance += float(args[0])
    elif type == 'withdraw':
        try:
            charged = book[who].withdraw(float(args[0]))
            fees = fees + charged - float(args[0])
        except ValueError as err:
            print('refused:', err)


def make_log():
    n = 0

    def log_line(who, amt=0.0):
        nonlocal n
        n += 1
        return f"{n:>3} {who:<8} {amt:>9.2f}"

    return log_line


def show_all(ordered=True):
    log_line = make_log()
    people = sorted(book) if ordered else list(book)
    for who in people:
        print(log_line(who, amt=book[who].balance))
    top = max(people, key=lambda who, book=book: book[who].balance)
    if any((poor := who) for who in people if book[who].balance < 10):
        print('low balance:', poor)
    print(f"richest: {top}, opened: {count_open}, fees: {fees:.2f}")
    return [who for who in people if book[who].balance > 0]


def any_open():
    return len(book) > 0


def show_none():
    print('no accounts')
    return []


count_open = 0
fees = 0.0
if __name__ == '__main__':
    process(['open ann', 'open bo', 'deposit ann 100', 'withdraw ann 30', 'withdraw bo 5', 'deposit bo 8'])
