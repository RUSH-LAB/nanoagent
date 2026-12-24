"""The bundled ingredient table, read exactly, and the units a recipe line is measured in.

Every number is the Fraction its decimal text names (0.98 is 49/50), so all arithmetic is exact.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from pathlib import Path

from contract import Nutrients, RecipeLine, Unit

DATA = Path(__file__).with_name("data") / "ingredients.json"
NUTRIENTS = (
    "calories_kcal",
    "total_fat_g",
    "saturated_fat_g",
    "trans_fat_g",
    "cholesterol_mg",
    "sodium_mg",
    "total_carbohydrate_g",
    "dietary_fiber_g",
    "total_sugars_g",
    "added_sugars_g",
    "protein_g",
)
# Grams in 1 of each mass unit, exactly: the international avoirdupois ounce and pound.
MASS_GRAMS = {
    Unit.G: Fraction(1),
    Unit.KG: Fraction(1000),
    Unit.OZ: Fraction("28.349523125"),
    Unit.LB: Fraction("453.59237"),
}
PORTION_UNITS = (Unit.CUP, Unit.TBSP, Unit.TSP, Unit.PIECE)
MOST_LINES = 10
MOST_GRAMS = Fraction(100_000)  # 100 kg: far above any recipe, so more is a typo
HALF = Fraction(1, 2)


@dataclass(frozen=True)
class Ingredient:
    id: str
    name: str
    per_100g: dict[str, Fraction]
    portions: dict[Unit, Fraction]
    piece: str
    note: str


@cache
def table() -> tuple[str, dict[str, Ingredient]]:
    """(the data file's sha256, its ingredients by id, in the file's order)."""
    raw = DATA.read_bytes()
    data = json.loads(raw, parse_float=Fraction)
    ingredients = {
        item["id"]: Ingredient(
            id=item["id"],
            name=item["name"],
            per_100g={key: Fraction(item["per_100g"][key]) for key in NUTRIENTS},
            portions={Unit(unit): Fraction(grams) for unit, grams in item["portions"].items()},
            piece=item["piece"],
            note=item["note"],
        )
        for item in data["ingredients"]
    }
    return hashlib.sha256(raw).hexdigest(), ingredients


def ingredient(identifier: str) -> Ingredient:
    found = table()[1].get(identifier)
    if found is None:
        raise ValueError(f"unknown ingredient id {identifier!r}: list_ingredients gives every id")
    return found


def exact(number: float) -> Fraction:
    """A number given as JSON, as the decimal it is written as (its shortest repr): 0.1 is 1/10."""
    return Fraction(repr(number))


def unit_grams(item: Ingredient, unit: Unit) -> Fraction:
    if unit in MASS_GRAMS:
        return MASS_GRAMS[unit]
    if unit not in item.portions:
        offered = ", ".join(option.value for option in (*MASS_GRAMS, *item.portions))
        raise ValueError(f"{item.id} cannot be measured in {unit.value}: use {offered}")
    return item.portions[unit]


def line_grams(lines: list[RecipeLine]) -> list[Fraction]:
    """Each line's exact grams, after checking the lines make a recipe."""
    if not 1 <= len(lines) <= MOST_LINES:
        raise ValueError(f"a recipe has 1 to {MOST_LINES} ingredient lines, not {len(lines)}")
    grams = []
    for number, line in enumerate(lines, 1):
        if not math.isfinite(line.amount) or line.amount <= 0:
            raise ValueError(f"line {number}: the amount must be a number above 0, not {line.amount!r}")
        grams.append(exact(line.amount) * unit_grams(ingredient(line.ingredient), line.unit))
    if sum(grams) > MOST_GRAMS:
        raise ValueError("the recipe weighs over the 100 kg limit: check each amount and unit")
    return grams


def nutrient_totals(lines: list[RecipeLine], grams: list[Fraction]) -> dict[str, Fraction]:
    """The recipe's exact nutrients: each line's grams times its ingredient's amount per 100 g, summed."""
    return {
        key: sum(
            (weight * ingredient(line.ingredient).per_100g[key] / 100 for line, weight in zip(lines, grams)),
            Fraction(0),
        )
        for key in NUTRIENTS
    }


def six(value: Fraction) -> float:
    """``value`` rounded half up to 6 decimals, as a float."""
    return float(Fraction(math.floor(value * 10**6 + HALF), 10**6))


def nutrients(values: dict[str, Fraction]) -> Nutrients:
    return Nutrients(**{key: six(values[key]) for key in NUTRIENTS})
