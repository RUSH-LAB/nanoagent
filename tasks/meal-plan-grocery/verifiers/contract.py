"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


DECIMAL = "A decimal string, such as '1.25'"


WHOLE = "A whole number as a decimal string: digits only, no sign, point or leading zero, such as '33'"


class Family(Enum):
    VOLUME = "volume"
    WEIGHT = "weight"
    COUNT = "count"


class StdUnit(Enum):
    ML = "ml"
    G = "g"
    COUNT = "count"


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
class UnitRow(Output):
    unit: Annotated[str, "The unit"]
    family: Annotated[Family, "The unit's family; amounts never convert between families"]
    factor: Annotated[str, "How many of the family's standard unit (ml, g or count) one of this unit is, exactly"]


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
