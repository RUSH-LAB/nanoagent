"""The student's contract types that reference.py uses, as plain dataclasses."""

from dataclasses import dataclass


@dataclass
class CodeBlock:
    index: int
    line: int
    code: str
    closed: bool
    valid: bool
    error: str


@dataclass
class Heading:
    level: int
    title: str
    line: int


@dataclass
class AuditInput:
    markdown: str


@dataclass
class AuditOutput:
    blocks: list[CodeBlock]
    headings: list[Heading]
    all_valid: bool
