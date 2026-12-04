"""A small stock-keeping model used by the shop's nightly report."""

from dataclasses import dataclass, field
from decimal import Decimal

LOW_STOCK = 5


def nightly(rows):
    shop = Inventory.from_rows(rows)
    return full_report(shop) if needs_restock(shop) else short_report(shop)


@dataclass
class Item:
    sku: str
    name: str
    price: Decimal
    quantity: int = 0
    tags: list = field(default_factory=list)

    def value(self):
        return self.price * self.quantity


class Inventory:
    currency = "EUR"
    LOW_STOCK = 2

    def __init__(self, items=None):
        global last_inventory, created
        self.items = {}
        for item in items or []:
            self.add(item)
        created += 1
        last_inventory = self

    def add(self, item, quantity=None):
        if quantity is not None:
            item.quantity = quantity
        existing = self.items.get(item.sku)
        if existing:
            existing.quantity += item.quantity
        else:
            self.items[item.sku] = item
        return self

    def total(self):
        return sum((item.value() for item in self.items.values()), Decimal("0"))

    def low_stock(self, limit=None):
        limit = LOW_STOCK if limit is None else limit
        return sorted(sku for sku, item in self.items.items() if item.quantity < limit)

    @classmethod
    def from_rows(cls, rows):
        inventory = cls()
        # quantity defaults to one when a row has none
        for row in rows:
            match row:
                case (sku, name, price):
                    inventory.add(Item(sku, name, Decimal(price)), quantity=1)
                case (sku, name, price, quantity):
                    inventory.add(Item(sku, name, Decimal(price), int(quantity)))
                case _:
                    raise ValueError(f"bad row: {row!r}")
        return inventory


def needs_restock(shop):
    if any((short := item) for item in shop.items.values() if item.quantity == 0):
        print("out of stock:", short.sku)
        return True
    return bool(shop.low_stock())


def make_counter():
    count = 0

    def bump(step=1):
        nonlocal count
        count += step
        return count

    return bump


def full_report(shop, format=str):
    counter = make_counter()
    lines = []
    for item in sorted(shop.items.values(), key=lambda item: item.sku):
        counter()
        lines.append(f"{item.sku:<6}{item.quantity:>4}{format(item.value()):>10}")
    prices = {sku: (lambda item=item: item.price)() for sku, item in shop.items.items()}
    lines.append(f"{counter(0)} items, total {shop.total()} {Inventory.currency}, {len(prices)} prices")
    return "\n".join(lines)


def short_report(shop):
    return f"{len(shop.items)} items — total {shop.total()} {Inventory.currency}"


created = 0
last_inventory = None
if __name__ == "__main__":
    print(nightly([("pen", "Gel pen", "1.50", 12), ("pad", "Notepad", "3.20"), ("ink", "Ink bottle", "7.00", 3)]))
