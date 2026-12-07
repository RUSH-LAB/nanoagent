"""The two enums of the student's contract that rules.py uses."""

from enum import Enum


class Mark(str, Enum):
    HIT = "HIT"
    NEAR = "NEAR"
    MISS = "MISS"


class Status(str, Enum):
    SCORED = "scored"
    INVALID = "invalid"
    UNPLAYED = "unplayed"
