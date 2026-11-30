"""The shopping rules, written again apart from src/plugin/rules.py and sharing no code with it.

A wrong rule would have to be written the same wrong way twice for the answer key to pass."""

import math
import re
from decimal import Decimal
from fractions import Fraction

from contract import Family, StdUnit

DECIMAL = re.compile(r"(0|[1-9][0-9]*)(\.[0-9]*[1-9])?")
WHOLE = re.compile(r"0|[1-9][0-9]*")
UNIT_OF = {Family.VOLUME: StdUnit.ML, Family.WEIGHT: StdUnit.G, Family.COUNT: StdUnit.COUNT}
UNIT_ORDER = [StdUnit.ML, StdUnit.G, StdUnit.COUNT]


def exact(text):
    """A canonical decimal string as an exact fraction."""
    return Fraction(Decimal(text))


def normal(text):
    return text.strip().lower()


def rounded_up(by_family):
    """{standard unit: whole amount} for {family: exact amount}, each rounded up."""
    return {UNIT_OF[family]: math.ceil(value) for family, value in by_family.items()}


def judge(key):
    """{ingredient: outcome} for every ingredient a meal with servings needs. An outcome is a dict whose kind is
    'item' (with unit, amount, need, have), 'covered' (with unit, need, have) or 'flag' (with needed, pantry,
    each {standard unit: whole amount})."""
    table = {row.unit: (row.family, exact(row.factor)) for row in key.units}
    recipes = {recipe.name: recipe for recipe in key.recipes}
    rows = []
    for meal in key.meals:
        planned = int(meal.servings)
        if planned == 0:
            continue
        recipe = recipes[meal.recipe]
        for line in recipe.lines:
            family, factor = table[line.unit]
            rows.append((normal(line.ingredient), family, exact(line.amount) * factor * planned / int(recipe.serves)))
    need = {}
    for ingredient, family, value in rows:
        by_family = need.setdefault(ingredient, {})
        by_family[family] = by_family.get(family, Fraction(0)) + value
    held = {}
    for entry in key.pantry:
        ingredient = normal(entry.ingredient)
        if ingredient in need:
            family, factor = table[entry.unit]
            by_family = held.setdefault(ingredient, {})
            by_family[family] = by_family.get(family, Fraction(0)) + exact(entry.amount) * factor
    outcomes = {}
    for ingredient, families in need.items():
        stock = held.get(ingredient, {})
        if len(families) > 1 or any(family not in families for family in stock):
            outcomes[ingredient] = {"kind": "flag", "needed": rounded_up(families), "pantry": rounded_up(stock)}
            continue
        family = next(iter(families))
        value, have = families[family], stock.get(family, Fraction(0))
        unit = UNIT_OF[family]
        if value - have > 0:
            outcomes[ingredient] = {"kind": "item", "unit": unit, "amount": math.ceil(value - have), "need": value, "have": have}
        else:
            outcomes[ingredient] = {"kind": "covered", "unit": unit, "need": value, "have": have}
    return outcomes


def shown(value):
    """A non-negative fraction as a decimal: exact when it ends, else '≈' and 6 places."""
    rest, twos, fives = value.denominator, 0, 0
    while rest % 2 == 0:
        rest, twos = rest // 2, twos + 1
    while rest % 5 == 0:
        rest, fives = rest // 5, fives + 1
    places = max(twos, fives) if rest == 1 else 6
    digits = math.floor(value * 10**places + Fraction(1, 2))
    whole, part = divmod(digits, 10**places)
    text = str(whole) if places == 0 else f"{whole}.{part:0{places}d}".rstrip("0").rstrip(".")
    return text if rest == 1 else f"≈{text}"


def amounts_text(by_unit):
    """{standard unit: whole amount} as '75 g, 1 count', or 'none'."""
    parts = [f"{by_unit[unit]} {unit.value}" for unit in UNIT_ORDER if unit in by_unit]
    return ", ".join(parts) or "none"
