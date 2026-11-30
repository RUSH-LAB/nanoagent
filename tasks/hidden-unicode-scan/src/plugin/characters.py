"""inspect_line: the facts Unicode records for every character of a line outside ASCII, unclassified."""

from __future__ import annotations

import unicodedata
from pathlib import Path

from contract import Character, InspectInput, InspectOutput
from plugin import cases


def inspect_line(given: InspectInput, workspace: Path) -> InspectOutput:
    lines = cases.lines(given.case)
    if not 1 <= given.line <= len(lines):
        raise ValueError(f"case {given.case} has lines 1 to {len(lines)}, not {given.line}")
    line = lines[given.line - 1]
    characters = [
        Character(
            column=column,
            codepoint=f"U+{ord(char):04X}",
            name=unicodedata.name(char, ""),
            category=unicodedata.category(char),
        )
        for column, char in enumerate(line, start=1)
        if not char.isascii()
    ]
    return InspectOutput(line=given.line, length=len(line), characters=characters)
