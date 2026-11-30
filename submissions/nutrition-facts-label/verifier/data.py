"""The bundled ingredient table as the verifier reads it, and the verifier's own exact sums over a recipe.

The verifier reads src/plugin/data/ingredients.json itself and imports none of the plugin's code, so a
slip in the plugin's unit conversion or sums shows as a disagreement with these."""

import hashlib
import json
from decimal import Decimal
from fractions import Fraction
from functools import cache
from pathlib import Path

from .checks import written

DATA = Path(__file__).resolve().parent.parent / "src" / "plugin" / "data" / "ingredients.json"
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
AMOUNTS = ("grams", *NUTRIENTS)  # what a recipe totals: its weight, then its nutrients
# Grams in 1 of each mass unit: the international avoirdupois ounce and pound, exactly.
MASS = {
    "g": Fraction(1),
    "kg": Fraction(1000),
    "oz": Fraction(28_349_523_125, 10**9),
    "lb": Fraction(45_359_237, 10**5),
}
PORTIONS = ("cup", "tbsp", "tsp", "piece")
MOST_LINES = 10
MOST_SERVINGS = 100
MOST_NAME = 100
MOST_GRAMS = 100_000  # 100 kg
PLACES = 6  # measure_recipe returns its numbers rounded half up to 6 decimals


@cache
def table():
    """(the data file's sha256, {id: {"name", "per_100g", "portions", "piece", "note"}}, in the file's order)."""
    raw = DATA.read_bytes()
    data = json.loads(raw.decode("utf-8"), parse_float=Decimal)
    ingredients = {}
    for item in data["ingredients"]:
        ingredients[item["id"]] = {
            "name": item["name"],
            "per_100g": {key: Fraction(item["per_100g"][key]) for key in NUTRIENTS},
            "portions": {unit: Fraction(grams) for unit, grams in item["portions"].items()},
            "piece": item["piece"],
            "note": item["note"],
        }
    return hashlib.sha256(raw).hexdigest(), ingredients


def sha256():
    return table()[0]


def ingredients():
    return table()[1]


def grams_per_unit(identifier, unit):
    """Grams in 1 ``unit`` (a contract Unit) of the ingredient, or None when it has no such portion."""
    if unit.value in MASS:
        return MASS[unit.value]
    return ingredients()[identifier]["portions"].get(unit.value)


def lines_problem(lines):
    """What makes ``lines`` (contract RecipeLines) no recipe, or None."""
    if not 1 <= len(lines) <= MOST_LINES:
        return f"a recipe has 1 to {MOST_LINES} ingredient lines, not {len(lines)}"
    total = Fraction(0)
    for number, line in enumerate(lines, 1):
        if line.ingredient not in ingredients():
            return f"line {number}: unknown ingredient id {line.ingredient!r}: list_ingredients gives every id"
        amount = written(line.amount)
        if amount is None or amount <= 0:
            return f"line {number}: the amount must be a number above 0, not {line.amount!r}"
        per_unit = grams_per_unit(line.ingredient, line.unit)
        if per_unit is None:
            offered = [*MASS, *ingredients()[line.ingredient]["portions"]]
            return f"line {number}: {line.ingredient} has no {line.unit.value} portion; it is measured in {', '.join(offered)}"
        total += amount * per_unit
    if total > MOST_GRAMS:
        return f"the recipe weighs over the {MOST_GRAMS // 1000} kg limit: check each amount and unit"
    return None


def name_problem(name, servings):
    if not name.strip():
        return "the recipe's name is blank"
    if len(name) > MOST_NAME:
        return f"the recipe's name is longer than {MOST_NAME} characters"
    if not 1 <= servings <= MOST_SERVINGS:
        return f"servings must be 1 to {MOST_SERVINGS}, not {servings}"
    return None


def line_weights(lines):
    """Each valid line's exact grams."""
    return [written(line.amount) * grams_per_unit(line.ingredient, line.unit) for line in lines]


def recipe_totals(lines):
    """The whole recipe's exact grams and nutrients, keyed by AMOUNTS: line by line, grams x amount per 100 g / 100."""
    totals = dict.fromkeys(AMOUNTS, Fraction(0))
    for grams, line in zip(line_weights(lines), lines):
        per_100g = ingredients()[line.ingredient]["per_100g"]
        totals["grams"] += grams
        for key in NUTRIENTS:
            totals[key] += grams * per_100g[key] / 100
    return totals


def to_places(value, places=PLACES):
    """``value`` rounded half up to ``places`` decimals, exactly."""
    scale = 10**places
    whole, rest = divmod(value * scale, 1)
    return Fraction(whole + (1 if rest >= Fraction(1, 2) else 0), scale)


def returned(value):
    """A total as measure_recipe returns it: 6 decimals, as a float."""
    return float(to_places(value))
