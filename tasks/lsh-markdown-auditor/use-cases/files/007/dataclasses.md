# Getting started with dataclasses

This page is part of the onboarding docs for the inventory service. It covers the few dataclass features
we use in `models.py` and why.

## A plain dataclass

```python title="models.py"
from dataclasses import dataclass


@dataclass
class Item:
    sku: str
    name: str
    quantity: int = 0
```

The decorator writes `__init__`, `__repr__` and `__eq__` for us.

## Defaults that are lists

A list default has to go through `field(default_factory=...)`, otherwise every instance would share one list.

```python title="models.py"
from dataclasses import dataclass, field


@dataclass
class Warehouse:
    code: str
    items: list[Item] = field(default_factory=list)

    def total(self) -> int:
        return sum(item.quantity for item in self.items)

## Frozen dataclasses

Locations never change once created, so we freeze them. Assigning to a field then raises
`FrozenInstanceError`.

```python title="models.py"
@dataclass(frozen=True)
class Location:
    aisle: str
    shelf: int
```

## Ordering

```python linenums="1"
@dataclass(order=True)
class Batch:
    expires: str
    sku: str
    quantity: int


batches = sorted([Batch("2025-03-01", "A-1", 4), Batch("2024-12-15", "B-7", 10)])
print(batches[0].sku)
```

## Matching on items

Since we moved to Python 3.12 we use `match` in the restock job:

```python
def restock_message(item: Item) -> str:
    match item:
        case Item(quantity=0):
            return f"{item.name} is out of stock"
        case Item(quantity=q) if q < 5:
            return f"only {q} left of {item.name}"
        case _:
            return "fine"
```

## Converting to a dict

```python
from dataclasses import asdict

payload = asdict(Item("A-1", "bolts", 40))
print(payload["quantity"]
```

That's all you need for the first week. Questions go to the #inventory-dev channel.
