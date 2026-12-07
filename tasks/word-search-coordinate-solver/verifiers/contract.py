"""The types of the student's contract.py that the solver uses, copied unchanged but for slimconfig's Output base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Direction(Enum):
    NORTH = "N"
    NORTHEAST = "NE"
    EAST = "E"
    SOUTHEAST = "SE"
    SOUTH = "S"
    SOUTHWEST = "SW"
    WEST = "W"
    NORTHWEST = "NW"


@dataclass
class WordSearchInput:
    grid: Annotated[
        list[str],
        "A non-empty rectangular grid of exact-match characters, one row per string.",
    ]
    target_words: Annotated[
        list[str],
        "One or more non-empty target words to find, preserving the requested output order.",
    ]


@dataclass
class WordLocation:
    word: Annotated[str, "One target word from the input list."]
    found: Annotated[bool, "Whether the target word occurs in the grid."]
    start_row: Annotated[int | None, "One-based row of the first letter, or null when not found."]
    start_column: Annotated[int | None, "One-based column of the first letter, or null when not found."]
    end_row: Annotated[int | None, "One-based row of the final letter, or null when not found."]
    end_column: Annotated[int | None, "One-based column of the final letter, or null when not found."]
    direction: Annotated[
        Direction | None,
        "Direction from the first letter to the final letter, or null when not found.",
    ]
