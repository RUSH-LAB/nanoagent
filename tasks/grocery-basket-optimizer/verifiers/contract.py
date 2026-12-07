"""The student's contract.py, cut to the types the copied solver uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Unit(Enum):
    COUNT = "count"
    MILLILITER = "ml"
    LITER = "l"
    GRAM = "g"
    KILOGRAM = "kg"


@dataclass
class Requirement:
    item_id: Annotated[str, "Unique requested item, for example eggs, milk, or rice"]
    amount: Annotated[int, "Positive whole units; express fractions in ml or g"]
    unit: Unit
    required_tags: Annotated[list[str], "Every selected package of this item must have all these tags"]


@dataclass
class Package:
    package_id: str
    item_id: str
    amount: Annotated[int, "Amount in one indivisible package"]
    unit: Unit
    price_cents: Annotated[int, "Nonnegative price per package in hundredths of the declared currency"]
    stock: Annotated[int, "Available whole packages, from 0 to 8"]
    tags: Annotated[list[str], "Catalog claims, for example lactose_free; no inferred properties"]


@dataclass
class BasketInput:
    currency: Annotated[str, "One uppercase three-letter currency code; no conversion, tax, or fees"]
    requirements: Annotated[list[Requirement], "At most 6 requirements, with unique item IDs"]
    catalog: Annotated[list[Package], "At most 12 packages; product of (stock + 1) must not exceed 100000"]
