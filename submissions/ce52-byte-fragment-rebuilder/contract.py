"""Typed inputs and outputs for a bounded offline byte reconstruction task."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PIN_FRAGMENTS = "pin_fragments"
    READ_FRAGMENTS = "read_fragments"
    SAVE_RECONSTRUCTION = "save_reconstruction"


class Task(Enum):
    RECONSTRUCT_FILE = "reconstruct-file"


class Status(Enum):
    COMPLETE = "complete"
    INCOMPLETE = "incomplete"
    CONFLICT = "conflict"


@dataclass
class FragmentOutput(Output):
    id: Annotated[str, "Unique nonempty fragment label, at most 40 characters"]
    offset: Annotated[int, "Zero-based byte offset; fragment must lie wholly within the file"]
    data_hex: Annotated[str, "0 to 16 bytes as even-length hexadecimal; upper/lowercase accepted; no spaces"]


@dataclass
class ReconstructInput(Output):
    size: Annotated[int, "Target size in bytes, from 0 to 24"]
    fragments: Annotated[list[FragmentOutput], "At most 8 fragments in arbitrary order; agreeing overlaps are allowed"]


@dataclass
class PinOutput(Output):
    task: Annotated[ReconstructInput, "Original task, pinned privately before the agent starts"]
    prior_runs: Annotated[list[str], "Run tokens present before the task started"]


@dataclass
class ReadOutput(Output):
    run: Annotated[str, "Fresh run token; copy exactly"]
    task: Annotated[ReconstructInput, "Original size and fragments; no assembled bytes or answers provided"]


@dataclass
class ByteRangeOutput(Output):
    start: Annotated[int, "Inclusive zero-based byte index"]
    end: Annotated[int, "Exclusive byte index"]


@dataclass
class ReconstructionOutput(Output):
    run: Annotated[str, "Token from read_fragments"]
    task: Annotated[ReconstructInput, "Exact task input"]
    status: Annotated[Status, "conflict if any conflicting byte, else incomplete if any missing byte, else complete"]
    cells: Annotated[list[int], "Exactly size values in byte order: 0..255 known byte, -1 missing, -2 conflicting"]
    missing: Annotated[list[ByteRangeOutput], "Maximal contiguous ranges of -1 cells, ascending, end exclusive"]
    conflicts: Annotated[list[ByteRangeOutput], "Maximal contiguous ranges of -2 cells, ascending, end exclusive"]


@dataclass
class SaveInput(Output):
    run: Annotated[str, "Token from read_fragments"]
    task: Annotated[ReconstructInput, "Exact task input"]
    status: Annotated[Status, "conflict if any conflicting byte, else incomplete if any missing byte, else complete"]
    cells: Annotated[list[int], "Exactly size values in byte order: 0..255 known byte, -1 missing, -2 conflicting"]
    missing: Annotated[list[ByteRangeOutput], "Maximal contiguous ranges of -1 cells, ascending, end exclusive"]
    conflicts: Annotated[list[ByteRangeOutput], "Maximal contiguous ranges of -2 cells, ascending, end exclusive"]


TOOLS = {
    Tool.PIN_FRAGMENTS: (ReconstructInput, PinOutput),
    Tool.READ_FRAGMENTS: (ReconstructInput, ReadOutput),
    Tool.SAVE_RECONSTRUCTION: (SaveInput, ReconstructionOutput),
}
TASKS = {Task.RECONSTRUCT_FILE: (ReconstructInput, ReconstructionOutput)}
