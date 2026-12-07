"""The student's src/plugin/editor.py, cut to its edits (rotate, flip, recolor) and shortest, the fewest edits
that make the target; the tools around them are left out."""

from __future__ import annotations

import re


COLORS = {
    "K": "black",
    "W": "white",
    "R": "red",
    "G": "green",
    "B": "blue",
    "Y": "yellow",
    "O": "orange",
    "P": "purple",
}
SIDE = 6  # rows, and pixels in a row, of every picture
MOST_EDITS = 4
ANGLES = {"90": 1, "180": 2, "270": 3}  # degrees -> clockwise quarter turns
DIRECTIONS = ("horizontal", "vertical")
# Every rotate and flip adds up to one of these 8; a recolor after it makes any reachable target.
MOVES = [
    [],
    ["rotate 90"],
    ["rotate 180"],
    ["rotate 270"],
    ["flip horizontal"],
    ["flip vertical"],
    ["rotate 90", "flip horizontal"],
    ["rotate 90", "flip vertical"],
]


def rotate(rows: list[str], turns: int) -> list[str]:
    """``rows`` turned clockwise a quarter, ``turns`` times: each new row is a column read bottom to top."""
    for _ in range(turns):
        rows = ["".join(column) for column in zip(*reversed(rows), strict=True)]
    return rows


def flip(rows: list[str], direction: str) -> list[str]:
    """``rows`` mirrored: horizontal swaps left and right, vertical swaps top and bottom."""
    return [row[::-1] for row in rows] if direction == "horizontal" else rows[::-1]


def recolor(rows: list[str], changes: dict[str, str]) -> list[str]:
    """``rows`` with every color in ``changes`` replaced at once, so R>B B>R swaps red and blue."""
    return ["".join(changes.get(pixel, pixel) for pixel in row) for row in rows]


def _words(edit: str) -> list[str]:
    return re.sub(r"\s*>\s*", ">", edit).split()


def _changes(words: list[str]) -> dict[str, str]:
    changes: dict[str, str] = {}
    for change in words:
        old, arrow, new = change.upper().partition(">")
        if not arrow or old not in COLORS or new not in COLORS:
            raise ValueError(f"{change!r} is not a color change like R>B")
        if old in changes:
            raise ValueError(f"{old} is changed twice")
        changes[old] = new
    if not changes:
        raise ValueError("recolor names no color change, like R>B")
    return changes


def edit(rows: list[str], one: str) -> list[str]:
    """``rows`` after one edit, read ignoring case and extra spaces; an edit that cannot be read raises."""
    words = _words(one)
    action = words[0].lower() if words else ""
    if action == "rotate":
        if len(words) != 2 or words[1] not in ANGLES:
            raise ValueError("rotate takes 90, 180 or 270")
        return rotate(rows, ANGLES[words[1]])
    if action == "flip":
        if len(words) != 2 or words[1].lower() not in DIRECTIONS:
            raise ValueError("flip takes horizontal or vertical")
        return flip(rows, words[1].lower())
    if action == "recolor":
        return recolor(rows, _changes(words[1:]))
    raise ValueError("an edit starts with rotate, flip or recolor")


def edited(rows: list[str], edits: list[str]) -> list[str]:
    """``rows`` after ``edits``, in order."""
    if len(edits) > MOST_EDITS:
        raise ValueError(f"there may be at most {MOST_EDITS} edits, not {len(edits)}")
    for number, one in enumerate(edits, 1):
        try:
            rows = edit(rows, one)
        except ValueError as error:
            raise ValueError(f"edit {number} ({one!r}) is not an edit: {error}") from None
    return rows


def _color_changes(rows: list[str], target: list[str]) -> dict[str, str] | None:
    """The one color change per color that makes ``rows`` the target, or None when a color would need two."""
    changes: dict[str, str] = {}
    for pixel, wanted in zip("".join(rows), "".join(target), strict=True):
        if changes.setdefault(pixel, wanted) != wanted:
            return None
    return {old: new for old, new in sorted(changes.items()) if old != new}


def shortest(picture: list[str], target: list[str]) -> list[str] | None:
    """The fewest edits that make the target from the picture, or None when no edits do."""
    found = None
    for moves in MOVES:
        changes = _color_changes(edited(picture, moves), target)
        if changes is None:
            continue
        edits = moves + (["recolor " + " ".join(f"{old}>{new}" for old, new in changes.items())] if changes else [])
        if found is None or len(edits) < len(found):
            found = edits
    return found
