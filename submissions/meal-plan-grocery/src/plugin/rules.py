"""The shopping rules, as the README pins them. load_week's answer key is computed here, in exact fractions."""

from __future__ import annotations

import re
from collections import defaultdict
from fractions import Fraction

from contract import Amount, Family, Flag, Item, Meal, Recipe, StdUnit, Stock, UnitRow

DECIMAL = re.compile(r"(0|[1-9][0-9]*)(\.[0-9]*[1-9])?")  # canonical: no sign, exponent or needless zero
WHOLE = re.compile(r"0|[1-9][0-9]*")
STANDARD = {Family.VOLUME: StdUnit.ML, Family.WEIGHT: StdUnit.G, Family.COUNT: StdUnit.COUNT}
ORDER = [Family.VOLUME, Family.WEIGHT, Family.COUNT]


def name(text: str) -> str:
    """An ingredient's name for matching: lowercased and trimmed."""
    return text.strip().lower()


def ceiling(value: Fraction) -> int:
    return -(-value.numerator // value.denominator)


def standard(amount: str, unit: str, units: dict[str, UnitRow]) -> tuple[Family, Fraction]:
    """``amount`` of ``unit`` in its family's standard unit, exactly."""
    row = units[unit]
    return row.family, Fraction(amount) * Fraction(row.factor)


def totals(meals: list[Meal], pantry: list[Stock], recipes: dict[str, Recipe], units: dict[str, UnitRow]):
    """({ingredient: {family: need}}, {ingredient: {family: stock}}): each line scaled by planned / base servings
    and converted to its standard unit; a meal for 0 servings adds nothing."""
    need: dict[str, dict[Family, Fraction]] = defaultdict(lambda: defaultdict(Fraction))
    for meal in meals:
        if int(meal.servings) == 0:
            continue
        recipe = recipes[meal.recipe]
        scale = Fraction(int(meal.servings), int(recipe.serves))
        for line in recipe.lines:
            family, value = standard(line.amount, line.unit, units)
            need[name(line.ingredient)][family] += value * scale
    stock: dict[str, dict[Family, Fraction]] = defaultdict(lambda: defaultdict(Fraction))
    for entry in pantry:
        family, value = standard(entry.amount, entry.unit, units)
        stock[name(entry.ingredient)][family] += value
    return need, stock


def amounts(by_family: dict[Family, Fraction]) -> list[Amount]:
    return [Amount(amount=str(ceiling(by_family[f])), unit=STANDARD[f]) for f in ORDER if f in by_family]


def shopping(meals, pantry, recipes, units) -> tuple[list[Item], list[Flag]]:
    """The shopping list and the flags, each sorted by ingredient."""
    need, stock = totals(meals, pantry, recipes, units)
    items: list[Item] = []
    flags: list[Flag] = []
    for ingredient in sorted(need):
        families, held = need[ingredient], stock.get(ingredient, {})
        if len(families) > 1 or set(held) - set(families):
            flags.append(Flag(ingredient=ingredient, needed=amounts(families), pantry=amounts(held)))
            continue
        [(family, value)] = families.items()
        left = value - held.get(family, Fraction(0))
        if left > 0:
            items.append(Item(ingredient=ingredient, amount=str(ceiling(left)), unit=STANDARD[family]))
    return items, flags
