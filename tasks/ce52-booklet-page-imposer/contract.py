"""Typed declarations for a deterministic booklet task."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PIN_DOCUMENT = "pin_document"
    READ_LAYOUT = "read_layout"
    SAVE_BOOKLET = "save_booklet"


class Task(Enum):
    IMPOSE_BOOKLET = "impose-booklet"


@dataclass
class BookletInput(Output):
    pages: Annotated[
        list[str],
        "0 to 32 unique nonempty page IDs in reading order, at most 40 characters each; __BLANK__ is reserved",
    ]


@dataclass
class PinOutput(Output):
    task: Annotated[BookletInput, "Exact original document input"]
    prior_runs: Annotated[list[str], "Run IDs already present before this task"]


@dataclass
class ReadOutput(Output):
    run: Annotated[str, "Run token; copy unchanged"]
    task: Annotated[BookletInput, "Original task input"]
    padded_pages: Annotated[list[str], "Ordered IDs with __BLANK__ appended to a multiple of four"]
    sheet_count: Annotated[int, "Number of sheets to build: len(padded_pages) / 4; 0 for an empty document"]


@dataclass
class SheetOutput(Output):
    sheet: Annotated[int, "Sheet number, starting at 1, outside sheet first"]
    front_left: Annotated[str, "Page ID printed on the front, left side, or __BLANK__"]
    front_right: Annotated[str, "Page ID printed on the front, right side, or __BLANK__"]
    back_left: Annotated[str, "Page ID printed on the back, left side, or __BLANK__"]
    back_right: Annotated[str, "Page ID printed on the back, right side, or __BLANK__"]


@dataclass
class SaveInput(Output):
    run: Annotated[str, "Run token from read_layout"]
    task: Annotated[BookletInput, "Original task copied unchanged"]
    sheets: Annotated[
        list[SheetOutput], "All sheets, numbered from 1 and ordered outside to inside, with every page ID placed by the fold rule"
    ]


@dataclass
class BookletOutput(Output):
    run: Annotated[str, "Run token from read_layout"]
    task: Annotated[BookletInput, "Original task input"]
    sheets: Annotated[list[SheetOutput], "The printing plan saved as JSON"]


TOOLS = {
    Tool.PIN_DOCUMENT: (BookletInput, PinOutput),
    Tool.READ_LAYOUT: (BookletInput, ReadOutput),
    Tool.SAVE_BOOKLET: (SaveInput, BookletOutput),
}
TASKS = {Task.IMPOSE_BOOKLET: (BookletInput, BookletOutput)}
