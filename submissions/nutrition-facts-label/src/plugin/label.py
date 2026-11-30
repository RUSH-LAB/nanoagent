"""pin_label, the reference: a recipe's exact per-serving amounts and the panel the FDA rules declare.

The rules are 21 CFR 101.9(c)'s, as the task states them. "Nearest x" rounds half up (a tie goes
up), on the exact amount; a "less than" declaration counts as 0 for its % Daily Value.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from contract import ExactAmounts, Nutrient, NutrientRow, PinnedLabelOutput, PinnedLine, RecipeInput
from plugin.table import HALF, NUTRIENTS, exact, line_grams, nutrient_totals, six, table

MOST_SERVINGS = 100
MOST_NAME = 100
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


def text(value: Fraction) -> str:
    """An exact amount as text: its decimal when that ends, else p/q."""
    denominator = value.denominator
    for prime in (2, 5):
        while denominator % prime == 0:
            denominator //= prime
    if denominator != 1:
        return f"{value.numerator}/{value.denominator}"
    places = 0
    while (value * 10**places).denominator != 1:
        places += 1
    whole = value * 10**places
    digits = str(whole.numerator).rjust(places + 1, "0")
    return digits if places == 0 else f"{digits[:-places]}.{digits[-places:]}"


def name_problem(name: str, servings: int) -> str | None:
    """What is wrong with a recipe's name or servings, or None."""
    if not name.strip():
        return "the recipe's name is blank"
    if len(name) > MOST_NAME:
        return f"the recipe's name is longer than {MOST_NAME} characters"
    if not 1 <= servings <= MOST_SERVINGS:
        return f"servings must be 1 to {MOST_SERVINGS}, not {servings}"
    return None


def pin_label(recipe: RecipeInput, workspace: Path) -> PinnedLabelOutput:
    problem = name_problem(recipe.name, recipe.servings)
    if problem:
        raise ValueError(problem)
    weights = line_grams(recipe.ingredients)
    totals = {"grams": sum(weights, Fraction(0)), **nutrient_totals(recipe.ingredients, weights)}
    per_serving = {key: value / recipe.servings for key, value in totals.items()}
    panel = declare(per_serving)
    # The agent sees measure_recipe's totals, rounded to 6 decimals: they must declare the same panel.
    seen = declare({key: exact(six(value)) / recipe.servings for key, value in totals.items()})
    if seen != panel:
        raise ValueError(
            "this recipe's exact amounts and measure_recipe's 6-decimal totals round to different labels:"
            " an amount sits within a millionth of a rounding boundary; change an amount slightly"
        )
    return PinnedLabelOutput(
        name=recipe.name,
        servings=recipe.servings,
        data_sha256=table()[0],
        lines=[
            PinnedLine(ingredient=line.ingredient, amount=line.amount, unit=line.unit, grams=text(weight))
            for line, weight in zip(recipe.ingredients, weights)
        ],
        per_serving=ExactAmounts(**{key: text(per_serving[key]) for key in ("grams", *NUTRIENTS)}),
        serving_size_g=panel.serving_size_g,
        calories=panel.calories,
        rows=panel.rows,
    )
