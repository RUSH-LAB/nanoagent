"""Stock levels for the shop, read from the supplier's CSV export, and the nightly reorder report."""

import csv
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

LOW_STOCK = 5
REORDER_TO = 20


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
    LOW_STOCK = 2

    def __init__(self, items=()):
        self.items = {}
        for item in items:
            self.add(item)

    def __len__(self):
        return len(self.items)

    def add(self, item):
        if (existing := self.items.get(item.sku)) is not None:
            existing.quantity += item.quantity
        else:
            self.items[item.sku] = item

    def total(self):
        return sum((item.value() for item in self.items.values()), Decimal(0))

    def low_stock(self, limit=LOW_STOCK):
        return sorted(sku for sku, item in self.items.items() if item.quantity < limit)

    def is_low(self, sku):
        return self.items[sku].quantity < LOW_STOCK


def load(path):
    global rows_skipped, last_loaded
    rows_skipped = 0
    inventory = Inventory()
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.reader(f):
            try:
                match row:
                    case ["sku", *_]:
                        continue
                    case [sku, name, price]:
                        inventory.add(Item(sku, name, Decimal(price), quantity=1))
                    case [sku, name, price, quantity, *tags]:
                        inventory.add(Item(sku, name, Decimal(price), int(quantity), tags))
                    case _:
                        raise ValueError("wrong number of columns")
            except (InvalidOperation, ValueError) as err:
                print(f"skipping row {row!r} in {path}: {err}")
                rows_skipped += 1
    last_loaded = path
    return inventory


def restock_order(inventory, limit=LOW_STOCK):
    order = {}
    for sku in inventory.low_stock(limit):
        order[sku] = REORDER_TO - inventory.items[sku].quantity
    if any((missing := sku) for sku in order if inventory.items[sku].quantity == 0):
        print("out of stock, order first:", missing)
    return order


def nightly_report(inventory, order, format=str):
    total = Decimal(0)

    def line(item, units):
        nonlocal total
        cost = item.price * units
        total += cost
        return f"{item.sku:<8}{item.name:<20}{units:>4}  {format(cost):>10}"

    lines = [line(inventory.items[sku], units) for sku, units in sorted(order.items())]
    tags = sorted({tag for item in inventory.items.values() for tag in item.tags})
    lines.append(f"{len(lines)} items to reorder — €{total} (stock value €{inventory.total()})")
    if tags:
        lines.append("tags: " + ", ".join(tags))
    return "\n".join(lines)


if __name__ == "__main__":
    import sys

    inventory = load(sys.argv[1] if len(sys.argv) > 1 else "stock.csv")
    if rows_skipped:
        print(f"{rows_skipped} bad rows in {last_loaded}")
    order = restock_order(inventory)
    print(nightly_report(inventory, order) if order else f"{len(inventory)} items, nothing to reorder")
