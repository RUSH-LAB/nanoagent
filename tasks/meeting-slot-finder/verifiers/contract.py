"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


class Day(Enum):
    MON = "mon"
    TUE = "tue"
    WED = "wed"
    THU = "thu"
    FRI = "fri"
    SAT = "sat"
    SUN = "sun"


PEOPLE = "Everyone who must attend, each with their busy times; names are unique"


DAYS = "The days to search, each once"


DAY_START = "When the working day starts, HH:MM"


DAY_END = "When the working day ends, HH:MM, after day_start"


@dataclass
class Busy(Output):
    day: Annotated[Day, "The day"]
    start: Annotated[str, "When it starts, HH:MM, 00:00 to 24:00; 24:00 is the end of the day and may only end a span"]
    end: Annotated[str, "When it ends, after start; the minute it ends is free again"]


@dataclass
class Person(Output):
    name: Annotated[str, "The person's name"]
    busy: Annotated[list[Busy], "Their busy times; they may overlap or touch"]


@dataclass
class Gap(Output):
    day: Annotated[Day, "The day"]
    start: Annotated[str, "When everyone becomes free, HH:MM"]
    end: Annotated[str, "When someone is busy again or the working day ends, HH:MM"]
    minutes: Annotated[int, "The gap's length in minutes"]


@dataclass
class GapsInput(Output):
    people: Annotated[list[Person], PEOPLE]
    days: Annotated[list[Day], DAYS]
    day_start: Annotated[str, DAY_START]
    day_end: Annotated[str, DAY_END]


@dataclass
class GapsOutput(Output):
    gaps: Annotated[list[Gap], "Every stretch inside the working day when nobody is busy, in week order, then by time"]
