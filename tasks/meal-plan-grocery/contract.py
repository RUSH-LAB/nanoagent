"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output

WEEK = "A bundled week file's name, such as 'week-1.json'"
DECIMAL = "A decimal string, such as '1.25'"
WHOLE = "A whole number as a decimal string: digits only, no sign, point or leading zero, such as '33'"


class Tool(Enum):
    LOAD_WEEK = "load_week"
    READ_WEEK = "read_week"
    READ_RECIPES = "read_recipes"
    READ_UNITS = "read_units"
    CONVERT_ANY = "convert_any"


class Task(Enum):
    SHOP_WEEK = "shop-week"


class Family(Enum):
    VOLUME = "volume"
    WEIGHT = "weight"
    COUNT = "count"


class StdUnit(Enum):
    ML = "ml"
    G = "g"
    COUNT = "count"


@dataclass
class WeekInput(Output):
    week: Annotated[str, WEEK]


@dataclass
class Meal(Output):
    recipe: Annotated[str, "The recipe's name"]
    servings: Annotated[str, "The servings planned: a whole number, possibly '0'"]


@dataclass
class Stock(Output):
    ingredient: Annotated[str, "The ingredient's name, as written"]
    amount: Annotated[str, DECIMAL]
    unit: Annotated[str, "A unit in the unit table, such as 'cup'"]


@dataclass
class WeekOutput(Output):
    week: Annotated[str, WEEK]
    meals: Annotated[list[Meal], "The week's meals, as planned"]
    pantry: Annotated[list[Stock], "What the pantry holds, as written"]


@dataclass
class RecipesInput(Output):
    recipes: Annotated[list[str], "The recipes' names"]


@dataclass
class Line(Output):
    ingredient: Annotated[str, "The ingredient's name, as written"]
    amount: Annotated[str, DECIMAL]
    unit: Annotated[str, "A unit in the unit table, such as 'tbsp'"]


@dataclass
class Recipe(Output):
    name: Annotated[str, "The recipe's name"]
    serves: Annotated[str, "The servings the amounts make: a whole number, at least 1"]
    lines: Annotated[list[Line], "The recipe's ingredient lines"]


@dataclass
class RecipesOutput(Output):
    recipes: Annotated[list[Recipe], "One recipe per name asked for, in that order"]


@dataclass
class UnitsInput(Output):
    units: Annotated[list[str], "The units to look up, such as 'tsp'"]


@dataclass
class UnitRow(Output):
    unit: Annotated[str, "The unit"]
    family: Annotated[Family, "The unit's family; amounts never convert between families"]
    factor: Annotated[str, "How many of the family's standard unit (ml, g or count) one of this unit is, exactly"]


@dataclass
class UnitsOutput(Output):
    rows: Annotated[list[UnitRow], "One row per unit asked for, in that order"]


@dataclass
class Conversion(Output):
    amount: Annotated[str, DECIMAL]
    from_unit: Annotated[str, "The unit the amount is in"]
    to_unit: Annotated[str, "The unit to convert it to"]


@dataclass
class ConvertInput(Output):
    conversions: Annotated[list[Conversion], "The amounts to convert"]


@dataclass
class ConvertOutput(Output):
    amounts: Annotated[
        list[str],
        "Each converted amount, rounded to 6 decimals. Volume and weight convert into each other as water does"
        " (1 ml = 1 g); count converts only to count",
    ]


@dataclass
class Amount(Output):
    amount: Annotated[str, WHOLE]
    unit: Annotated[StdUnit, "The standard unit"]


@dataclass
class Item(Output):
    ingredient: Annotated[str, "The ingredient's name, lowercased and trimmed"]
    amount: Annotated[str, WHOLE]
    unit: Annotated[StdUnit, "The standard unit of the ingredient's family"]


@dataclass
class Flag(Output):
    ingredient: Annotated[str, "The ingredient's name, lowercased and trimmed"]
    needed: Annotated[list[Amount], "The week's total need in each family, rounded up"]
    pantry: Annotated[list[Amount], "The pantry's stock in each family, rounded up; [] when it holds none"]


@dataclass
class ShoppingOutput(Output):
    week: Annotated[str, WEEK]
    items: Annotated[list[Item], "What to buy, one entry per ingredient"]
    flags: Annotated[list[Flag], "The ingredients that cannot be combined, one entry per ingredient"]


@dataclass
class KeyOutput(Output):
    week: Annotated[str, WEEK]
    meals: Annotated[list[Meal], "The week's meals"]
    pantry: Annotated[list[Stock], "The week's pantry"]
    recipes: Annotated[list[Recipe], "Every recipe a meal names"]
    units: Annotated[list[UnitRow], "The whole unit table"]
    items: Annotated[list[Item], "The expected shopping list"]
    flags: Annotated[list[Flag], "The expected flags"]


TOOLS = {
    Tool.LOAD_WEEK: (WeekInput, KeyOutput),
    Tool.READ_WEEK: (WeekInput, WeekOutput),
    Tool.READ_RECIPES: (RecipesInput, RecipesOutput),
    Tool.READ_UNITS: (UnitsInput, UnitsOutput),
    Tool.CONVERT_ANY: (ConvertInput, ConvertOutput),
}
TASKS = {Task.SHOP_WEEK: (WeekInput, ShoppingOutput)}
