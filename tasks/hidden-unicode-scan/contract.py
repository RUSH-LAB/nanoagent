"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    READ_DOCUMENT = "read_document"
    INSPECT_LINE = "inspect_line"
    DOCUMENT_RECORD = "document_record"


class Task(Enum):
    SCAN_DOCUMENT = "scan-document"


class Category(Enum):
    ZERO_WIDTH = "zero_width"
    BIDI_CONTROL = "bidi_control"
    TAG = "tag"
    HOMOGLYPH = "homoglyph"


# How many built-in cases there are: a case is numbered 1 to CASES.
CASES = 6

CASE = "The case's number, 1 to 6"
LINES = "The document's lines in order, split at each newline, every character kept, invisible ones included"


@dataclass
class CaseInput(Output):
    case: Annotated[int, CASE]


@dataclass
class DocumentOutput(Output):
    case: Annotated[int, CASE]
    lines: Annotated[list[str], LINES]


@dataclass
class InspectInput(Output):
    case: Annotated[int, CASE]
    line: Annotated[int, "The line's number, 1 for the first"]


@dataclass
class Character(Output):
    column: Annotated[int, "Its column: 1 for the line's first character, counted in code points"]
    codepoint: Annotated[str, "Its code point, U+ and upper-case hex of at least 4 digits, e.g. U+200B"]
    name: Annotated[str, "Its Unicode name, e.g. ZERO WIDTH SPACE; empty for a code point Unicode leaves unnamed"]
    category: Annotated[str, "Its Unicode general category, e.g. Cf, Ll, So"]


@dataclass
class InspectOutput(Output):
    line: Annotated[int, "The line's number"]
    length: Annotated[int, "How many code points the line holds"]
    characters: Annotated[list[Character], "Every character of the line outside ASCII, by column; ASCII is left out"]


@dataclass
class RecordOutput(Output):
    case: Annotated[int, CASE]
    lines: Annotated[list[str], LINES]


@dataclass
class Finding(Output):
    line: Annotated[int, "The line's number, 1 for the first"]
    column: Annotated[int, "The column: 1 for the line's first character, counted in code points"]
    codepoint: Annotated[str, "The code point, U+ and upper-case hex of at least 4 digits, e.g. U+200B"]
    category: Annotated[Category, "Which kind of hidden character it is"]


@dataclass
class ScanOutput(Output):
    findings: Annotated[list[Finding], "Every hidden character in the document, each once, in any order"]
    tag_messages: Annotated[
        list[str], "The text each run of tag characters spells, run after run in the document's order"
    ]


TOOLS = {
    Tool.READ_DOCUMENT: (CaseInput, DocumentOutput),
    Tool.INSPECT_LINE: (InspectInput, InspectOutput),
    Tool.DOCUMENT_RECORD: (CaseInput, RecordOutput),
}
TASKS = {Task.SCAN_DOCUMENT: (CaseInput, ScanOutput)}
