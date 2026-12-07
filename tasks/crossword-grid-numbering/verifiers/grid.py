"""The student's numbering (src/plugin/grid.py: number, and the constants and types it uses)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

BLACK, WHITE = "#", "."


class Direction(Enum):
    ACROSS = "across"
    DOWN = "down"


@dataclass
class Entry:
    number: int
    direction: Direction
    row: int
    col: int
    length: int


def number(rows: list[str]) -> list[Entry]:
    """The standard numbering: reading row by row, a white cell that starts an across or down run of
    2 or more white cells gets the next number."""
    n = len(rows)

    def white(r: int, c: int) -> bool:
        return 0 <= r < n and 0 <= c < n and rows[r][c] == WHITE

    def run(r: int, c: int, dr: int, dc: int) -> int:
        length = 0
        while white(r + dr * length, c + dc * length):
            length += 1
        return length

    entries: list[Entry] = []
    next_number = 1
    for r in range(n):
        for c in range(n):
            if not white(r, c):
                continue
            across = run(r, c, 0, 1) if not white(r, c - 1) else 0
            down = run(r, c, 1, 0) if not white(r - 1, c) else 0
            if across < 2 and down < 2:
                continue
            if across >= 2:
                entries.append(Entry(number=next_number, direction=Direction.ACROSS, row=r, col=c, length=across))
            if down >= 2:
                entries.append(Entry(number=next_number, direction=Direction.DOWN, row=r, col=c, length=down))
            next_number += 1
    return entries
