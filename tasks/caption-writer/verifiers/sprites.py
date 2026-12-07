"""What every caption-writer verifier shares: a sprite PNG read back into the solver's 6 rows of color letters,
the student's first_caption as EXPECTED, and the reply's clue checked with the student's own fact reader."""

import json
import re
from pathlib import Path

from PIL import Image

from captions import SIDE, facts, first_caption, holds

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
# The game's palette, as SKILL.md gives it.
PALETTE = {
    "K": (0, 0, 0),
    "W": (255, 255, 255),
    "R": (220, 40, 40),
    "G": (40, 160, 60),
    "B": (40, 90, 220),
    "Y": (250, 210, 40),
    "O": (245, 140, 30),
    "P": (140, 60, 180),
}
LETTER = {rgb: letter for letter, rgb in PALETTE.items()}


def rows(case, name):
    """The case's sprite file as the solver's picture: one letter per pixel block, row 1 first."""
    image = Image.open(FILES / case / name).convert("RGB")
    width, height = image.size
    if width != height or width % SIDE:
        raise ValueError(f"{name} is {width} by {height}, not a {SIDE} by {SIDE} grid of square blocks")
    block = width // SIDE
    pixels = image.load()
    grid = []
    for row in range(SIDE):
        letters = ""
        for column in range(SIDE):
            colors = {pixels[column * block + x, row * block + y] for x in range(block) for y in range(block)}
            if len(colors) != 1 or next(iter(colors)) not in LETTER:
                raise ValueError(f"{name}: the block at row {row + 1}, column {column + 1} is not one palette color")
            letters += LETTER[colors.pop()]
        grid.append(letters)
    return grid


def expected(case, clue_picture, other_picture):
    """One right answer: the student's first single-fact clue true of clue_picture and false of other_picture."""
    return [first_caption(rows(case, clue_picture), rows(case, other_picture))]


def check_clue(run, case, clue_picture, other_picture):
    """Whether the answer block's one line is a clue in the game's grammar, true of clue_picture and false of
    other_picture."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    lines = [line.strip() for line in found[-1].splitlines() if line.strip()]
    if len(lines) != 1:
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not one clue: {lines}"}
    try:
        read = facts(lines[0])
    except ValueError as error:
        return {"correct": False, "reason": f"the clue {lines[0]!r} cannot be read: {error}"}
    first, second = rows(case, clue_picture), rows(case, other_picture)
    false_of_first = [part for part in read if not holds(first, *part)]
    if false_of_first:
        return {"correct": False, "reason": f"the clue {lines[0]!r} is false of {clue_picture}: {false_of_first}"}
    if all(holds(second, *part) for part in read):
        return {"correct": False, "reason": f"the clue {lines[0]!r} is also true of {other_picture}"}
    return {"correct": True, "reason": f"the clue {lines[0]!r} fits {clue_picture} and not {other_picture}"}
