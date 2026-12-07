from __future__ import annotations

import json
import re
from pathlib import Path

from dataclasses import asdict as plain_output

from contract import CaptionOutput, CheckInput, CheckOutput, PicturesInput, ViewOutput

QUESTION = "Which caption is true of the first picture and false of the second?"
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
LETTERS = {word: letter for letter, word in COLORS.items()}
SIDE = 6  # rows, and pixels in a row, of every picture
MOST_FACTS = 3
TOP, BOTTOM, LEFT, RIGHT = range(3), range(3, 6), range(3), range(3, 6)
ALL = range(SIDE)
# Each region a fact may name -> (its rows, its columns), counted from 0; in the order find_caption tries them.
REGIONS = {
    "top-left": (TOP, LEFT),
    "top-right": (TOP, RIGHT),
    "bottom-left": (BOTTOM, LEFT),
    "bottom-right": (BOTTOM, RIGHT),
    "top half": (TOP, ALL),
    "bottom half": (BOTTOM, ALL),
    "left half": (ALL, LEFT),
    "right half": (ALL, RIGHT),
    **{f"row {number}": (range(number - 1, number), ALL) for number in range(1, SIDE + 1)},
    **{f"column {number}": (ALL, range(number - 1, number)) for number in range(1, SIDE + 1)},
    "middle": (range(2, 4), range(2, 4)),
    "anywhere": (ALL, ALL),
}
FORM = "a fact is '<color> in <region>' or 'no <color> in <region>'"
VIEW_FILE = "pictures.json"


def _region_key(name: str) -> str:
    return name.replace("-", " ")


REGION_KEYS = {_region_key(name): name for name in REGIONS}
FACT = re.compile(r"(no )?(\w+) in (?:the )?(.+)")


def fact(text: str) -> tuple[bool, str, str]:
    """``text`` read as (whether it says 'no', the color letter, the region's name); one it cannot read raises."""
    words = " ".join(text.lower().replace("-", " ").split())
    words = re.sub(r"(?<!\bin) anywhere$", " in anywhere", words)  # "red anywhere" reads as "red in anywhere"
    match = FACT.fullmatch(words)
    if not match:
        raise ValueError(FORM)
    negated, color, region = bool(match[1]), match[2], match[3]
    color = COLORS.get(color.upper(), color)  # a color letter, such as R, stands for its word
    if color not in LETTERS:
        raise ValueError(f"{color!r} is not a color: the colors are {', '.join(COLORS.values())}")
    if region not in REGION_KEYS:
        raise ValueError(f"{region!r} is not a region: the regions are {', '.join(REGIONS)}")
    return negated, LETTERS[color], REGION_KEYS[region]


def facts(caption: str) -> list[tuple[bool, str, str]]:
    """``caption``'s facts, split at commas and 'and'; a caption that cannot be read raises."""
    parts = [part for part in re.split(r",|\band\b", caption, flags=re.IGNORECASE) if part.strip()]
    if not parts:
        raise ValueError("the caption is empty")
    if len(parts) > MOST_FACTS:
        raise ValueError(f"the caption has {len(parts)} facts, more than {MOST_FACTS}")
    read = []
    for number, part in enumerate(parts, 1):
        try:
            read.append(fact(part))
        except ValueError as error:
            raise ValueError(f"fact {number} ({part.strip()!r}) is not a fact: {error}") from None
    return read


def wording(negated: bool, letter: str, region: str) -> str:
    place = region if region == "anywhere" else f"in {region}"
    return f"{'no ' if negated else ''}{COLORS[letter]} {place}"


def holds(rows: list[str], negated: bool, letter: str, region: str) -> bool:
    """Whether the fact is true of ``rows``: some pixel of that color in the region, or none for 'no'."""
    region_rows, region_columns = REGIONS[region]
    present = any(rows[row][column] == letter for row in region_rows for column in region_columns)
    return present != negated


def _every_fact():
    for region in REGIONS:
        for letter in COLORS:
            for negated in (False, True):
                yield negated, letter, region


def first_caption(first: list[str], second: list[str]) -> str | None:
    """The first single fact, in a fixed order, true of ``first`` and false of ``second``, or None."""
    for one in _every_fact():
        if holds(first, *one) and not holds(second, *one):
            return wording(*one)
    return None


def pictures_problem(given: PicturesInput) -> str | None:
    """What makes ``given`` not two pictures some caption tells apart, or None."""
    for what, rows in (("the first picture", given.first), ("the second picture", given.second)):
        if len(rows) != SIDE or any(len(row) != SIDE for row in rows):
            return f"{what} must be {SIDE} rows of {SIDE} pixels"
        if any(set(row) - set(COLORS) for row in rows):
            return f"{what} may hold only the color letters {' '.join(COLORS)}"
    if given.first == given.second:
        return "the two pictures are the same"
    # A caption is false of the second when one of its facts is: so some single fact must tell them apart.
    if first_caption(given.first, given.second) is None:
        return "no caption can tell the pictures apart: every fact is true of both or of neither"
    return None


def _checked(given: PicturesInput | CheckInput) -> None:
    problem = pictures_problem(PicturesInput(first=given.first, second=given.second))
    if problem:
        raise ValueError(problem)


def view_pictures(given: PicturesInput, workspace: Path) -> ViewOutput:
    """Both pictures, the colors they use and the regions a fact may name; it writes no caption."""
    _checked(given)
    used = sorted(set("".join(given.first + given.second)), key=list(COLORS).index)
    output = ViewOutput(
        path=VIEW_FILE,
        first=given.first,
        second=given.second,
        colors=[f"{letter} {COLORS[letter]}" for letter in used],
        regions=list(REGIONS),
        question=QUESTION,
    )
    saved = {key: value for key, value in plain_output(output).items() if key != "path"}
    (workspace / VIEW_FILE).write_text(json.dumps(saved, indent=1) + "\n", encoding="utf-8")
    return output


def check_caption(given: CheckInput, workspace: Path) -> CheckOutput:
    """Whether the caption is true of each picture, and which of its facts fail where."""
    _checked(given)
    try:
        read = facts(given.caption)
    except ValueError as error:
        return CheckOutput(False, False, False, [], [], str(error))
    fails_first = [wording(*one) for one in read if not holds(given.first, *one)]
    fails_second = [wording(*one) for one in read if not holds(given.second, *one)]
    true_first, true_second = not fails_first, not fails_second
    return CheckOutput(true_first, true_second, true_first and not true_second, fails_first, fails_second, "")


def find_caption(given: PicturesInput, workspace: Path) -> CaptionOutput:
    """The pinned reference: one single-fact caption that works; NanoAgent runs it out of the agent's sight."""
    _checked(given)
    return CaptionOutput(caption=first_caption(given.first, given.second))
