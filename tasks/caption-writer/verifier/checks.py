"""Checks shared by the tool verifiers. Pure functions of their arguments; they read captions and look at
pictures on their own, apart from src/plugin/captions.py, so a fault there cannot pass for an answer here."""

import re

WORDS = ["black", "white", "red", "green", "blue", "yellow", "orange", "purple"]
COLORS = dict(zip("KWRGBYOP", WORDS, strict=True))  # letter -> word
SIDE = 6  # rows, and pixels in a row, of every picture
MOST_FACTS = 3


def _box(rows, columns):
    return frozenset((row, column) for row in rows for column in columns)


# Each region's pixels as (row, column), counted from 0.
REGIONS = {
    "top-left": _box(range(3), range(3)),
    "top-right": _box(range(3), range(3, 6)),
    "bottom-left": _box(range(3, 6), range(3)),
    "bottom-right": _box(range(3, 6), range(3, 6)),
    "top half": _box(range(3), range(6)),
    "bottom half": _box(range(3, 6), range(6)),
    "left half": _box(range(6), range(3)),
    "right half": _box(range(6), range(3, 6)),
    "middle": _box(range(2, 4), range(2, 4)),
    "anywhere": _box(range(6), range(6)),
}
for _n in range(1, SIDE + 1):
    REGIONS[f"row {_n}"] = _box([_n - 1], range(6))
    REGIONS[f"column {_n}"] = _box(range(6), [_n - 1])


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def read_fact(text):
    """(says 'no', color word, region name) for ``text``, or the reason it is not a fact, as a string."""
    words = text.lower().replace("-", " ").split()
    negated = words[:1] == ["no"]
    words = words[1:] if negated else words
    if words[-1:] == ["anywhere"] and words[-2:-1] != ["in"]:
        words = [*words[:-1], "in", "anywhere"]  # "red anywhere" reads as "red in anywhere"
    if len(words) < 3 or words[1] != "in":
        return "a fact is '<color> in <region>' or 'no <color> in <region>'"
    color = COLORS.get(words[0].upper(), words[0])
    place = " ".join(words[3:] if words[2] == "the" else words[2:])
    region = next((name for name in REGIONS if name.replace("-", " ") == place), None)
    if color not in WORDS:
        return f"{words[0]!r} is not a color"
    if region is None:
        return f"{place!r} is not a region"
    return negated, color, region


def read_caption(caption):
    """(the caption's facts, None), or (None, the reason it cannot be read)."""
    parts = [part.strip() for part in re.split(r",|\band\b", caption, flags=re.IGNORECASE)]
    parts = [part for part in parts if part]
    if not parts:
        return None, "the caption is empty"
    if len(parts) > MOST_FACTS:
        return None, f"the caption has {len(parts)} facts, more than {MOST_FACTS}"
    read = []
    for number, part in enumerate(parts, 1):
        fact = read_fact(part)
        if isinstance(fact, str):
            return None, f"fact {number} ({part!r}) is not a fact: {fact}"
        read.append(fact)
    return read, None


def wording(fact):
    negated, color, region = fact
    return f"{'no ' if negated else ''}{color} {region if region == 'anywhere' else 'in ' + region}"


def true_of(rows, fact):
    negated, color, region = fact
    seen = {COLORS[rows[row][column]] for row, column in REGIONS[region]}
    return (color in seen) != negated


def failing(rows, read):
    """The wording of each fact in ``read`` that is not true of ``rows``."""
    return [wording(fact) for fact in read if not true_of(rows, fact)]


def told_apart(first, second):
    """Whether some single fact is true of ``first`` and false of ``second``."""
    for pixels in REGIONS.values():
        here, there = {first[r][c] for r, c in pixels}, {second[r][c] for r, c in pixels}
        # A color in one picture's region but not the other's makes a fact, with 'no' when only the second has it.
        if here != there:
            return True
    return False


def pictures_problem(pictures):
    """What makes ``pictures`` not two pictures some caption tells apart, or None."""
    for what, rows in (("the first picture", pictures.first), ("the second picture", pictures.second)):
        if len(rows) != SIDE or any(len(row) != SIDE for row in rows):
            return f"{what} must be {SIDE} rows of {SIDE} pixels"
        if any(set(row) - set(COLORS) for row in rows):
            return f"{what} may hold only the color letters {' '.join(COLORS)}"
    if pictures.first == pictures.second:
        return "the two pictures are the same"
    if not told_apart(pictures.first, pictures.second):
        return "no caption can tell the pictures apart: every fact is true of both or of neither"
    return None


def verify_pictures(value):
    """verify_input of view_pictures and find_caption: their input is the two pictures."""
    problem = pictures_problem(value)
    if problem:
        return result(False, problem)
    return result(True, "input is valid")
