"""Typed declarations for a small deterministic dungeon replay."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PIN_LEVEL = "pin_level"
    READ_LEVEL = "read_level"
    SAVE_REPLAY = "save_replay"


class Task(Enum):
    REPLAY_GRID = "replay-grid"


class Case(Enum):
    TUTORIAL = "tutorial"
    DOORS = "doors"
    BOUNDARY = "boundary"


class Action(Enum):
    UP = "U"
    DOWN = "D"
    LEFT = "L"
    RIGHT = "R"
    WAIT = "W"


@dataclass
class ReplayInput(Output):
    case_id: Annotated[Case, "Original bundled level: tutorial, doors or boundary"]
    actions: Annotated[list[Action], "0 to 24 actions: U up, D down, L left, R right, W wait"]


@dataclass
class PinOutput(Output):
    task: Annotated[ReplayInput, "Original task input"]
    grid: Annotated[list[str], "Original level rows, pinned privately before the agent starts"]
    prior_runs: Annotated[list[str], "Run tokens present before the task"]


@dataclass
class ReadOutput(Output):
    run: Annotated[str, "Fresh run token; copy exactly"]
    task: Annotated[ReplayInput, "Original task input"]
    grid: Annotated[list[str], "Original rows, top to bottom; no actions have been simulated"]


@dataclass
class SaveInput(Output):
    run: Annotated[str, "Run token from read_level"]
    task: Annotated[ReplayInput, "Exact task input"]
    x: Annotated[int, "Final zero-based column; increases right"]
    y: Annotated[int, "Final zero-based row; increases down"]
    keys: Annotated[int, "Unspent keys after automatic pickups and door openings"]
    coins: Annotated[int, "Coins collected, one per C tile"]
    escaped: Annotated[bool, "True after entering E; all subsequent actions are invalid"]
    grid: Annotated[list[str], "Final rows: S becomes ., consumed K/C and opened D become .; E remains E"]
    invalid_actions: Annotated[list[int], "Zero-based indices of invalid actions, ascending and without duplicates"]


@dataclass
class ReplayOutput(Output):
    run: Annotated[str, "Run token from read_level"]
    task: Annotated[ReplayInput, "Exact task input"]
    x: Annotated[int, "Final zero-based column; increases right"]
    y: Annotated[int, "Final zero-based row; increases down"]
    keys: Annotated[int, "Unspent keys after automatic pickups and door openings"]
    coins: Annotated[int, "Coins collected, one per C tile"]
    escaped: Annotated[bool, "True after entering E; all subsequent actions are invalid"]
    grid: Annotated[list[str], "Final rows: S becomes ., consumed K/C and opened D become .; E remains E"]
    invalid_actions: Annotated[list[int], "Zero-based indices of invalid actions, ascending and without duplicates"]


TOOLS = {
    Tool.PIN_LEVEL: (ReplayInput, PinOutput),
    Tool.READ_LEVEL: (ReplayInput, ReadOutput),
    Tool.SAVE_REPLAY: (SaveInput, ReplayOutput),
}
TASKS = {Task.REPLAY_GRID: (ReplayInput, ReplayOutput)}
