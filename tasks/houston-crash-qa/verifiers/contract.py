"""The student's contract types that crashes.py uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum


class Column(Enum):
    DATE = "date"
    WEEKDAY = "weekday"
    HOUR = "hour"
    ROAD = "road"
    SEVERITY = "severity"
    VEHICLES = "vehicles"
    INJURIES = "injuries"
    WEATHER = "weather"
    LIGHTING = "lighting"


class Op(Enum):
    EQ = "eq"
    NE = "ne"
    GT = "gt"
    GE = "ge"
    LT = "lt"
    LE = "le"


class Question(Enum):
    RAIN_ON_I45 = "How many crashes happened on I-45 in the rain?"
    WORST_ROAD = "Which road had the most serious or fatal crashes?"
    NIGHT_VEHICLES = "What was the average number of vehicles in night-time crashes?"
    WEEKEND_HOUR = "Which hour of the day had the most crashes on weekends (Saturday and Sunday together)?"
    BIG_CRASH_INJURIES = "How many people were injured in total in crashes involving 3 or more vehicles?"
    FATAL_FOG_BW8_NIGHT = "How many fatal crashes happened on BW-8 in fog at night?"
    RISKIEST_WEATHER = "Which weather condition had the highest share of its crashes with at least one injury?"
    BW8_MEDIAN_HOUR = "What was the median hour of the day of crashes on BW-8?"
    I10_INJURY_WEEKDAY = "On which weekday did the most crashes with at least one injury happen on I-10?"
    NIGHT_PERCENT = "What percentage of all crashes happened at night?"
    WEEKEND_NIGHT_INJURY_ROAD = "Which road has the highest share of injury crashes among its weekend night crashes?"
    BW8_FOG_BIG_INJURED = "How many people were injured in total in fog crashes on BW-8 involving 3 or more vehicles?"
    I610_SERIOUS_MEDIAN_VEHICLES = "What was the median number of vehicles in serious crashes on I-610?"


class AnswerKind(Enum):
    NUMBER = "number"
    CATEGORY = "category"


@dataclass
class Filter:
    column: Column
    op: Op
    value: str


@dataclass
class AnswerKeyOutput:
    kind: AnswerKind
    number: float
    tolerance: float
    accepted: list[str]
