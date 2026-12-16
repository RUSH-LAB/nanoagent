"""The types of the student's contract.py that rules.py uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum


class Kind(Enum):
    FOOD = "food"
    ALCOHOL = "alcohol"


class CouponKind(Enum):
    PERCENT = "percent"
    AMOUNT = "amount"


@dataclass
class Line:
    item: str
    price: str
    qty: str
    kind: Kind
    shared_by: list[str]


@dataclass
class Coupon:
    kind: CouponKind
    value: str
    items: list[str]


@dataclass
class ReceiptOutput:
    receipt: str
    people: list[str]
    lines: list[Line]
    food_tax: str
    alcohol_tax: str
    tip: str
    coupons: list[Coupon]
    treat: list[str]
