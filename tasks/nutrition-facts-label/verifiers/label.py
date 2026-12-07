"""The student's declaration rules (label.py, without pin_label): the panel the FDA rules declare for exact
per-serving amounts.

The rules are 21 CFR 101.9(c)'s, as the task states them. "Nearest x" rounds half up (a tie goes
up), on the exact amount; a "less than" declaration counts as 0 for its % Daily Value.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

from contract import Nutrient, NutrientRow

HALF = Fraction(1, 2)
DAILY_VALUES = {
    Nutrient.TOTAL_FAT_G: 78,
    Nutrient.SATURATED_FAT_G: 20,
    Nutrient.CHOLESTEROL_MG: 300,
    Nutrient.SODIUM_MG: 2300,
    Nutrient.TOTAL_CARBOHYDRATE_G: 275,
    Nutrient.DIETARY_FIBER_G: 28,
    Nutrient.ADDED_SUGARS_G: 50,
}


@dataclass(frozen=True)
class Declared:
    amount: Fraction
    less_than: bool = False


def nearest(value: Fraction, step: Fraction | int) -> Fraction:
    """``value`` to the nearest multiple of ``step``, a tie going up."""
    return math.floor(value / step + HALF) * Fraction(step)


def calories(value: Fraction) -> Fraction:
    if value < 5:
        return Fraction(0)
    return nearest(value, 5 if value <= 50 else 10)


def fat(value: Fraction) -> Declared:
    if value < HALF:
        return Declared(Fraction(0))
    return Declared(nearest(value, HALF if value < 5 else 1))


def cholesterol(value: Fraction) -> Declared:
    if value < 2:
        return Declared(Fraction(0))
    if value <= 5:
        return Declared(Fraction(5), less_than=True)
    return Declared(nearest(value, 5))


def sodium(value: Fraction) -> Declared:
    if value < 5:
        return Declared(Fraction(0))
    return Declared(nearest(value, 5 if value <= 140 else 10))


def grams(value: Fraction) -> Declared:
    """Total carbohydrate, dietary fiber, total and added sugars, protein."""
    if value < HALF:
        return Declared(Fraction(0))
    if value < 1:
        return Declared(Fraction(1), less_than=True)
    return Declared(nearest(value, 1))


RULES = {
    Nutrient.TOTAL_FAT_G: fat,
    Nutrient.SATURATED_FAT_G: fat,
    Nutrient.TRANS_FAT_G: fat,
    Nutrient.CHOLESTEROL_MG: cholesterol,
    Nutrient.SODIUM_MG: sodium,
    Nutrient.TOTAL_CARBOHYDRATE_G: grams,
    Nutrient.DIETARY_FIBER_G: grams,
    Nutrient.TOTAL_SUGARS_G: grams,
    Nutrient.ADDED_SUGARS_G: grams,
    Nutrient.PROTEIN_G: grams,
}


def percent(nutrient: Nutrient, declared: Declared) -> int | None:
    if nutrient not in DAILY_VALUES:
        return None
    amount = Fraction(0) if declared.less_than else declared.amount
    return int(nearest(amount * 100 / DAILY_VALUES[nutrient], 1))


@dataclass(frozen=True)
class Panel:
    serving_size_g: int
    calories: int
    rows: list[NutrientRow]


def declare(per_serving: dict[str, Fraction]) -> Panel:
    """The declared panel for exact per-serving amounts (keyed grams and contract.NUTRIENTS's names)."""
    rows = []
    for nutrient, rule in RULES.items():
        declared = rule(per_serving[nutrient.value])
        rows.append(
            NutrientRow(
                nutrient=nutrient,
                amount=float(declared.amount),
                less_than=declared.less_than,
                dv=percent(nutrient, declared),
            )
        )
    return Panel(
        serving_size_g=int(nearest(per_serving["grams"], 1)),
        calories=int(calories(per_serving["calories_kcal"])),
        rows=rows,
    )

