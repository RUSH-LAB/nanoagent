"""The student's contract types the solver reads (submissions/dinner-plan-verifier/contract.py), as plain dataclasses."""

from dataclasses import dataclass


@dataclass
class Step:
    id: str
    label: str
    duration: int
    after: list[str]
    hands_on: bool
    equipment: str | None
    temperature: int | None


@dataclass
class Recipe:
    name: str
    steps: list[Step]
    finish: str
    min_hold: int
    max_hold: int


@dataclass
class Oven:
    id: str
    initial_temperature: int


@dataclass
class Transition:
    before: int
    after: int
    duration: int


@dataclass
class InspectDinnerOutput:
    recipes: list[Recipe]
    ovens: list[Oven]
    burners: list[str]
    transitions: list[Transition]
    earliest_minute: int
    serving_minute: int
