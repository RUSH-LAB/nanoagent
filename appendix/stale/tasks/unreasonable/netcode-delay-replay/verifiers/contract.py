"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


class FrameStatus(Enum):
    INTERPOLATED = "interpolated"
    HELD = "held"
    WAITING = "waiting"


class ShotStatus(Enum):
    HIT = "hit"
    MISS = "miss"
    TOO_OLD = "too_old"
    NO_HISTORY = "no_history"


HISTORY = "The server's record of the target player, in increasing tick_ms order, each tick once"


X = "Game units, an integer from -1000000 to 1000000"


DELAY = "The client's render (interpolation) delay in ms, 0 to 10000: it draws the world this long in the past"


RADIUS = "The target's hit radius in game units, 1 to 10000"


MAX_REWIND = "The longest the server rewinds, in ms, 0 to 10000; a shot needing more is too_old"


@dataclass
class Snapshot(Output):
    tick_ms: Annotated[int, "The server time this snapshot describes, in ms, 0 or more"]
    arrived_ms: Annotated[int | None, "When it reached the client, in ms, at or after tick_ms; null if it was lost"]
    x: Annotated[int, X]
    y: Annotated[int, X]


@dataclass
class Sample(Output):
    tick_ms: Annotated[int, "The server time, in ms, 0 or more"]
    x: Annotated[int, X]
    y: Annotated[int, X]


@dataclass
class RewindInput(Output):
    history: Annotated[list[Sample], HISTORY]
    received_ms: Annotated[int, "When the server received the shot, in ms"]
    latency_ms: Annotated[int, "The shooter's one-way latency in ms, 0 to 5000"]
    delay_ms: Annotated[int, DELAY]
    max_rewind_ms: Annotated[int, MAX_REWIND]
    aim_x: Annotated[int, "Where the shooter aimed, game units"]
    aim_y: Annotated[int, "Where the shooter aimed, game units"]
    radius: Annotated[int, RADIUS]


@dataclass
class RewindOutput(Output):
    rewind_ms: Annotated[int, "received_ms minus latency_ms minus delay_ms: the server time the shooter was seeing"]
    status: Annotated[
        ShotStatus,
        "too_old when latency_ms + delay_ms exceeds max_rewind_ms; else no_history when rewind_ms is outside the"
        " history; else hit when the squared distance from the aim to the target is at most radius squared; else miss",
    ]
    target_x: Annotated[int | None, "The target at rewind_ms, interpolated and rounded half up; null if too_old or no_history"]
    target_y: Annotated[int | None, "The target at rewind_ms, interpolated and rounded half up; null if too_old or no_history"]
    distance_sq: Annotated[int | None, "The squared distance from the aim to (target_x, target_y); null if too_old or no_history"]
