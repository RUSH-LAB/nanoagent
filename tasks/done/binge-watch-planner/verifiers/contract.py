"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


class Outcome(Enum):
    FINISHED = "finished"
    LEFT = "left"
    OUT_OF_TIME = "out-of-time"


STAMP = 'A local date and time "YYYY-MM-DD HH:MM", 24-hour, with no time zone, e.g. "2026-03-02 19:00"'


DAY = 'A local calendar day "YYYY-MM-DD"'


SHOW = "The show's title, exactly as the watchlist writes it"


LEAVES = (
    "When the show leaves the platform, a local date and time; null when it never leaves. An episode "
    "may be watched only if it ends at or before this"
)


EPISODE_NUMBER = "The episode's number, as the watchlist gives it"


@dataclass
class Episode(Output):
    number: Annotated[int, EPISODE_NUMBER]
    minutes: Annotated[int, "How long the episode runs, in whole minutes"]


@dataclass
class Show(Output):
    title: Annotated[str, SHOW]
    leaves: Annotated[str | None, LEAVES]
    episodes: Annotated[list[Episode], "Its episodes, in the order they must be watched"]


@dataclass
class Watchlist(Output):
    shows: Annotated[list[Show], "The shows, in the order they must be watched"]


@dataclass
class Block(Output):
    start: Annotated[str, STAMP]
    end: Annotated[str, STAMP]


@dataclass
class Week(Output):
    first_day: Annotated[str, DAY]
    last_day: Annotated[str, DAY]
    blocks: Annotated[list[Block], "The free-time blocks, in order, never overlapping and never merged"]
