"""The tools. Every one reads only the bundled data in data/ and writes nothing."""

from __future__ import annotations

import json
import re
from fractions import Fraction
from pathlib import Path

from contract import (
    ConvertInput,
    ConvertOutput,
    Family,
    KeyOutput,
    Line,
    Meal,
    Recipe,
    RecipesInput,
    RecipesOutput,
    Stock,
    UnitRow,
    UnitsInput,
    UnitsOutput,
    WeekInput,
    WeekOutput,
)
from plugin.rules import DECIMAL, STANDARD, WHOLE, shopping

DATA = Path(__file__).parent / "data"
WEEK_NAME = re.compile(r"[a-z0-9-]+\.json")


def positive(text: object, what: str) -> str:
    if not (isinstance(text, str) and DECIMAL.fullmatch(text) and Fraction(text) > 0):
        raise ValueError(f"{what} must be a positive canonical decimal string, not {text!r}")
    return text


def units() -> dict[str, UnitRow]:
    """The unit table, checked: each family's standard unit has factor 1."""
    table: dict[str, UnitRow] = {}
    for row in json.loads((DATA / "units.json").read_text(encoding="utf-8")):
        if row["unit"] in table:
            raise ValueError(f"units.json lists {row['unit']!r} twice")
        table[row["unit"]] = UnitRow(unit=row["unit"], family=Family(row["family"]), factor=positive(row["factor"], "a factor"))
    for family, unit in STANDARD.items():
        if unit.value not in table or (table[unit.value].family, table[unit.value].factor) != (family, "1"):
            raise ValueError(f"units.json must give {unit.value} as the {family.value} standard, with factor 1")
    return table


def recipes() -> dict[str, Recipe]:
    table = units()
    found: dict[str, Recipe] = {}
    for recipe in json.loads((DATA / "recipes.json").read_text(encoding="utf-8")):
        if recipe["name"] in found:
            raise ValueError(f"recipes.json lists {recipe['name']!r} twice")
        if not (WHOLE.fullmatch(recipe["serves"]) and int(recipe["serves"]) >= 1):
            raise ValueError(f"{recipe['name']} must serve a whole number of at least 1")
        lines = []
        for line in recipe["lines"]:
            if line["unit"] not in table:
                raise ValueError(f"{recipe['name']} uses the unknown unit {line['unit']!r}")
            lines.append(Line(ingredient=line["ingredient"], amount=positive(line["amount"], "an amount"), unit=line["unit"]))
        found[recipe["name"]] = Recipe(name=recipe["name"], serves=recipe["serves"], lines=lines)
    return found


def load(week: str) -> WeekOutput:
    """The week file ``week``, checked against the recipes and the unit table."""
    if not WEEK_NAME.fullmatch(week):
        raise ValueError(f"{week!r} is not a week file name (lowercase letters, digits and '-', then .json)")
    path = DATA / "weeks" / week
    if not path.is_file():
        weeks = sorted(file.name for file in (DATA / "weeks").glob("*.json"))
        raise FileNotFoundError(f"no week {week!r}: the weeks are {', '.join(weeks)}")
    data = json.loads(path.read_text(encoding="utf-8"))
    known, table = recipes(), units()
    meals = []
    for meal in data["meals"]:
        if meal["recipe"] not in known:
            raise ValueError(f"{week} plans the unknown recipe {meal['recipe']!r}")
        if not WHOLE.fullmatch(meal["servings"]):
            raise ValueError(f"{week} plans {meal['servings']!r} servings: a whole number is needed")
        meals.append(Meal(recipe=meal["recipe"], servings=meal["servings"]))
    pantry = []
    for entry in data["pantry"]:
        if entry["unit"] not in table:
            raise ValueError(f"{week}'s pantry uses the unknown unit {entry['unit']!r}")
        pantry.append(Stock(ingredient=entry["ingredient"], amount=positive(entry["amount"], "an amount"), unit=entry["unit"]))
    return WeekOutput(week=week, meals=meals, pantry=pantry)


def load_week(given: WeekInput) -> KeyOutput:
    week, known, table = load(given.week), recipes(), units()
    used = [known[name] for name in dict.fromkeys(meal.recipe for meal in week.meals)]
    items, flags = shopping(week.meals, week.pantry, known, table)
    return KeyOutput(
        week=week.week, meals=week.meals, pantry=week.pantry, recipes=used, units=list(table.values()), items=items, flags=flags
    )


def read_week(given: WeekInput) -> WeekOutput:
    return load(given.week)


def read_recipes(given: RecipesInput) -> RecipesOutput:
    known = recipes()
    missing = [name for name in given.recipes if name not in known]
    if missing:
        raise ValueError(f"no recipe {missing[0]!r}: the recipes are {', '.join(sorted(known))}")
    return RecipesOutput(recipes=[known[name] for name in given.recipes])


def read_units(given: UnitsInput) -> UnitsOutput:
    table = units()
    missing = [unit for unit in given.units if unit not in table]
    if missing:
        raise ValueError(f"no unit {missing[0]!r}: the units are {', '.join(table)}")
    return UnitsOutput(rows=[table[unit] for unit in given.units])


def text(value: Fraction) -> str:
    """A non-negative ``value`` rounded to 6 decimals, half up, as a canonical decimal string, in integers."""
    millionths = (value * 10**6 * 2 + 1) // 2
    whole, part = divmod(millionths, 10**6)
    return f"{whole}.{part:06d}".rstrip("0").rstrip(".")


def convert_any(given: ConvertInput) -> ConvertOutput:
    table = units()
    out = []
    for conversion in given.conversions:
        for unit in (conversion.from_unit, conversion.to_unit):
            if unit not in table:
                raise ValueError(f"no unit {unit!r}")
        source, target = table[conversion.from_unit], table[conversion.to_unit]
        if (source.family is Family.COUNT) != (target.family is Family.COUNT):
            raise ValueError(f"count converts only to count, not {conversion.from_unit} to {conversion.to_unit}")
        # Volume and weight meet at water: 1 ml = 1 g.
        value = Fraction(positive(conversion.amount, "an amount")) * Fraction(source.factor) / Fraction(target.factor)
        out.append(text(value))
    return ConvertOutput(amounts=out)

