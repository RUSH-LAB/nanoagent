"""A golfer's league Handicap Index under the World Handicap System's calculation, as SKILL.md states it."""

import csv
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
# Scoring differentials on record: (how many of the lowest are averaged, the adjustment).
TABLE = {3: (1, -2), 4: (1, -1), 5: (1, 0), 6: (2, -1), 7: (2, 0), 8: (2, 0), 9: (3, 0), 10: (3, 0), 11: (3, 0),
         12: (4, 0), 13: (4, 0), 14: (4, 0), 15: (5, 0), 16: (5, 0), 17: (6, 0), 18: (6, 0), 19: (7, 0), 20: (8, 0)}


def tenth(value):
    """value rounded to the nearest tenth, halves up."""
    return Fraction((Decimal(value.numerator) / Decimal(value.denominator)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def whole(value):
    """value rounded to the nearest whole number, halves up."""
    return int((Decimal(value.numerator) / Decimal(value.denominator)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def courses(path):
    """{(course, tees): (course rating, slope, [par of each hole], [stroke index of each hole])}."""
    with path.open(encoding="utf-8", newline="") as file:
        return {(row["Course"], row["Tees"]): (Fraction(row["Course Rating"]), int(row["Slope Rating"]),
                                               [int(row[f"Par {hole}"]) for hole in range(1, 19)],
                                               [int(row[f"SI {hole}"]) for hole in range(1, 19)])
                for row in csv.DictReader(file)}


def rounds(path):
    """[(date, course, tees, [score of each hole or None])] in date order."""
    with path.open(encoding="utf-8", newline="") as file:
        found = [(row["Date"], row["Course"], row["Tees"], [int(row[f"Hole {hole}"]) if row[f"Hole {hole}"].strip() else None for hole in range(1, 19)])
                 for row in csv.DictReader(file)]
    dates = [day for day, *_ in found]
    assert len(set(dates)) == len(dates), "one round a day"
    return sorted(found)


def index_of(differentials):
    """The Handicap Index from the scoring record (each differential with its reductions), or None below 3 scores."""
    recent = differentials[-20:]
    if len(recent) < 3:
        return None
    count, adjustment = TABLE[len(recent)]
    lowest = sorted(value for value in recent)[:count]
    return min(tenth(sum(lowest) / count + adjustment), Fraction(54))


def record(case):
    """[(date, differential)] of every round that counts, and the Handicap Index after the last."""
    tees = courses(FILES / case / "courses.csv")
    differentials, reductions, dates = [], [], []
    for day, course, tee, scores in rounds(FILES / case / "rounds.csv"):
        if sum(score is not None for score in scores) < 14:
            continue
        rating, slope, pars, strokes_index = tees[(course, tee)]
        index = index_of([value - cut for value, cut in zip(differentials, reductions)])
        if index is None:
            limits = [par + 5 for par in pars]
            received = [0] * 18
        else:
            handicap = whole(index * Fraction(slope, 113) + rating - sum(pars))
            received = [handicap // 18 + (1 if si <= handicap % 18 else 0) for si in strokes_index]
            limits = [par + 2 + strokes for par, strokes in zip(pars, received)]
        adjusted = sum(par + strokes if score is None else min(score, limit) for score, par, strokes, limit in zip(scores, pars, received, limits))
        differential = tenth(Fraction(113, slope) * (adjusted - rating))
        differentials.append(differential)
        reductions.append(Fraction(0))
        dates.append(day)
        if index is not None and index - differential >= 7:
            cut = 2 if index - differential >= 10 else 1
            for at in range(max(len(reductions) - 20, 0), len(reductions)):
                reductions[at] += cut
    final = index_of([value - cut for value, cut in zip(differentials, reductions)])
    return list(zip(dates, differentials))[-20:], final


def text(value):
    return f"{Decimal(value.numerator) / Decimal(value.denominator):.1f}"


def expected(case):
    """The answer's lines: each counting round of the last 20 with its differential, then the Handicap Index."""
    recent, final = record(case)
    return [f"{day}: {text(value)}" for day, value in recent] + [f"Handicap Index: {'none' if final is None else text(final)}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for index, want in enumerate(expected_lines):
        got = lines[index] if index < len(lines) else None
        if got != want:
            return {"correct": False, "reason": f"line {index + 1} is {got!r}, expected {want!r}"}
    if len(lines) > len(expected_lines):
        return {"correct": False, "reason": f"extra line {lines[len(expected_lines)]!r}"}
    return {"correct": True, "reason": "every differential and the Handicap Index are right"}
