"""Lab 4 - accounts. Kevin Park"""

from dataclasses import dataclass, field

CHARGE = 1.50  # fee per withdrawal
MIN_BALANCE = 10.0
book = {}
log = []


def process(cmds):
    global fees, num_open
    num_open = 0
    fees = 0.0
    for cmd in cmds:
        handle(cmd.split())
    if book:
        show_all()
    else:
        print('nothing to show')


@dataclass
class Account:
    owner: str
    balance: float = 0.0
    log: list = field(default_factory=list)

    def withdraw(self, amt):
        due = amt + CHARGE
        if due > self.balance:
            raise ValueError(f'{self.owner} only has €{self.balance:.2f}, needs €{due:.2f}')
        self.balance -= due
        log.append(('withdraw', self.owner, amt))
        return due


def handle(parts):
    global fees, num_open
    # e.g. 'deposit ann 50'
    type, who, *args = parts
    if type == 'open':
        balance = float(args[0]) if args else 0.0
        book[who] = Account(owner=who, balance=balance)
        num_open += 1
    elif type == 'deposit':
        book[who].balance += float(args[0])
        log.append(('deposit', who, float(args[0])))
    elif type == 'withdraw':
        try:
            charged = book[who].withdraw(float(args[0]))
            fees += charged - float(args[0])
        except ValueError as err:
            print('err:', err)
    else:
        print('bad command:', type)


def counter():
    n = 0

    def next_n():
        nonlocal n
        n += 1
        return n

    return next_n


def show_all(book=book):
    num = counter()
    people = sorted(book)
    for who in people:
        print(f'{num():>3} {who:<8} {book[who].balance:>9.2f}')
    top = max(people, key=lambda who: book[who].balance)
    if any((low := who) for who in people if book[who].balance < MIN_BALANCE):
        print('low balance:', low)
    print(f'top: {top}, num_open: {num_open}, fees: {fees:.2f}, {len(log)} transactions')


if __name__ == '__main__':
    process(['open ann 20', 'open bo', 'deposit ann 80', 'withdraw ann 30', 'withdraw bo 5', 'deposit bo 8'])
