from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    AUDIT_MARKDOWN = "audit_markdown"
    REFERENCE_AUDIT = "reference_audit"


class Task(Enum):
    AUDIT_EXPLANATION = "audit-explanation"


@dataclass
class CodeBlock(Output):
    index: Annotated[int, "Position among the document's Python blocks, from 0"]
    line: Annotated[int, "Line number, from 1, of the block's opening fence"]
    code: Annotated[str, "The block's lines between the fences, joined by newlines"]
    closed: Annotated[bool, "False when the document ends before the closing fence"]
    valid: Annotated[bool, "True when the code parses as Python"]
    error: Annotated[str, "Why the code does not parse, or an empty string when it does"]


@dataclass
class Heading(Output):
    level: Annotated[int, "Number of # characters, 1 to 6"]
    title: Annotated[str, "The heading text, without the # characters"]
    line: Annotated[int, "Line number, from 1"]


@dataclass
class AuditInput(Output):
    markdown: Annotated[str, "A Markdown explanation document"]


@dataclass
class AuditOutput(Output):
    blocks: Annotated[list[CodeBlock], "Every Python code block, in document order"]
    headings: Annotated[list[Heading], "Every ATX heading outside code blocks, in document order"]
    all_valid: Annotated[bool, "True when every block is closed and valid; also true when there are no blocks"]


TOOLS = {
    Tool.AUDIT_MARKDOWN: (AuditInput, AuditOutput),
    Tool.REFERENCE_AUDIT: (AuditInput, AuditOutput),
}
TASKS = {
    Task.AUDIT_EXPLANATION: (AuditInput, AuditOutput),
}
