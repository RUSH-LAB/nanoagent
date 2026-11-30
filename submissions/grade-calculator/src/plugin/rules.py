"""The grading rules, in exact arithmetic: every number is a Fraction until it is cut or rounded.

An item's percentage is ``100 * earned / possible``; an ungraded item earns 0. A late item loses
``late_points_per_day`` percentage points for each day it is late, at most ``late_points_max``,
never below 0 -- the penalty is in percentage points, not a share of the score. The lowest
``drop_lowest`` items of a category go after that, and never the last one. A category's percentage
is the mean of the items it keeps, cut toward zero to :data:`PLACES` decimals.

The final percentage is built from those cut category values and nothing else, so the answer key
(``grade_all``) and the values the agent reads (``score_students``) can never disagree. It is their
weighted mean, rounded half up with ties away from zero to 2 decimals, and the letter follows from
that rounded value.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

from contract import Category, Cutoff, Letter, Syllabus

PLACES = 6  # decimals a category percentage is cut to
CUT = Decimal(1).scaleb(-PLACES)
CENT = Decimal("0.01")
HUNDRED = Fraction(100)
LETTERS = [Letter.A, Letter.B, Letter.C, Letter.D]  # F is everything below D


class RuleError(ValueError):
    """A syllabus or gradebook that does not follow the format."""


@dataclass(frozen=True)
class Item:
    category: str
    name: str
    earned: Fraction | None
    possible: Fraction
    days_late: int


@dataclass(frozen=True)
class Student:
    name: str
    items: tuple[Item, ...]


def number(value, where: str) -> Fraction:
    """``value`` as an exact Fraction; it must be a decimal string, as every number in the files is."""
    if not isinstance(value, str) or not value.strip():
        raise RuleError(f"{where} must be a decimal string, not {value!r}")
    try:
        return Fraction(Decimal(value.strip()))
    except (ArithmeticError, ValueError) as error:
        raise RuleError(f"{where} is not a number: {value!r}") from error


def cut(value: Fraction) -> Decimal:
    """``value`` cut toward zero to PLACES decimals: what a category percentage is reported as.

    The scaling is integer arithmetic, so the cut never depends on the decimal context's precision.
    """
    return Decimal(int(value * 10**PLACES)).scaleb(-PLACES).quantize(CUT)


def round_half_up(value: Fraction | Decimal) -> Decimal:
    """``value`` to 2 decimals, ties away from zero, decided on the exact value."""
    scaled = Fraction(value) * 100
    whole, rest = divmod(abs(scaled.numerator), scaled.denominator)
    if 2 * rest >= scaled.denominator:
        whole += 1
    return Decimal(-whole if scaled < 0 else whole).scaleb(-2).quantize(CENT)


def read_syllabus_data(data) -> Syllabus:
    """The ``Syllabus`` a parsed syllabus file states, or raise ``RuleError``."""
    if not isinstance(data, dict):
        raise RuleError("a syllabus is a JSON object")
    categories = data.get("categories")
    if not isinstance(categories, list) or not categories:
        raise RuleError("a syllabus names at least one category")
    names, made = set(), []
    for entry in categories:
        if not isinstance(entry, dict) or not isinstance(entry.get("name"), str) or not entry["name"]:
            raise RuleError("every category has a name")
        if entry["name"] in names:
            raise RuleError(f"category {entry['name']!r} is named twice")
        drop = entry.get("drop_lowest", 0)
        if not isinstance(drop, int) or isinstance(drop, bool) or drop < 0:
            raise RuleError(f"{entry['name']}: drop_lowest must be 0 or more")
        weight = number(entry.get("weight"), f"{entry['name']}: weight")
        if weight < 0:
            raise RuleError(f"{entry['name']}: weight must not be negative")
        names.add(entry["name"])
        made.append(Category(name=entry["name"], weight=str(entry["weight"]).strip(), drop_lowest=drop))
    total = sum(number(entry.weight, "weight") for entry in made)
    if total != HUNDRED:
        raise RuleError(f"the categories' weights total {total}, not 100")
    cutoffs = data.get("cutoffs")
    if not isinstance(cutoffs, dict) or {letter.value for letter in LETTERS} != set(cutoffs):
        raise RuleError("cutoffs names exactly A, B, C and D")
    made_cutoffs = [Cutoff(letter=letter, minimum=str(cutoffs[letter.value]).strip()) for letter in LETTERS]
    values = [number(entry.minimum, f"cutoff {entry.letter.value}") for entry in made_cutoffs]
    if values != sorted(values, reverse=True) or len(set(values)) != len(values):
        raise RuleError("the cutoffs must fall strictly from A to D")
    per_day = number(data.get("late_points_per_day"), "late_points_per_day")
    most = number(data.get("late_points_max"), "late_points_max")
    if per_day < 0 or most < 0:
        raise RuleError("the late penalty must not be negative")
    course = data.get("course")
    if not isinstance(course, str) or not course:
        raise RuleError("a syllabus names its course")
    return Syllabus(
        course=course,
        categories=made,
        late_points_per_day=str(data["late_points_per_day"]).strip(),
        late_points_max=str(data["late_points_max"]).strip(),
        cutoffs=made_cutoffs,
    )


def read_gradebook_data(data, syllabus: Syllabus) -> list[Student]:
    """Every student a parsed gradebook file holds, in its order, or raise ``RuleError``."""
    if not isinstance(data, dict) or not isinstance(data.get("students"), list) or not data["students"]:
        raise RuleError("a gradebook holds a students list with at least one student")
    known = {entry.name for entry in syllabus.categories}
    seen, made = set(), []
    for entry in data["students"]:
        if not isinstance(entry, dict) or not isinstance(entry.get("student"), str) or not entry["student"].strip():
            raise RuleError("every student has a name")
        name = entry["student"]
        if name in seen:
            raise RuleError(f"student {name!r} appears twice")
        seen.add(name)
        items = entry.get("items")
        if not isinstance(items, list):
            raise RuleError(f"{name}: items must be a list")
        made_items = []
        for item in items:
            if not isinstance(item, dict) or item.get("category") not in known:
                raise RuleError(f"{name}: every item names one of the syllabus's categories")
            if not isinstance(item.get("name"), str) or not item["name"]:
                raise RuleError(f"{name}: every item has a name")
            days = item.get("days_late", 0)
            if not isinstance(days, int) or isinstance(days, bool) or days < 0:
                raise RuleError(f"{name}/{item['name']}: days_late must be 0 or more")
            possible = number(item.get("possible"), f"{name}/{item['name']}: possible")
            if possible <= 0:
                raise RuleError(f"{name}/{item['name']}: possible must be more than 0")
            earned = None if item.get("earned") is None else number(item["earned"], f"{name}/{item['name']}: earned")
            if earned is not None and earned < 0:
                raise RuleError(f"{name}/{item['name']}: earned must not be negative")
            made_items.append(Item(item["category"], item["name"], earned, possible, days))
        made.append(Student(name=name, items=tuple(made_items)))
    return made


def item_percent(item: Item, syllabus: Syllabus) -> Fraction:
    """The item's percentage after its late penalty: exact, never below 0."""
    earned = Fraction(0) if item.earned is None else item.earned
    percent = HUNDRED * earned / item.possible
    if item.days_late:
        per_day = number(syllabus.late_points_per_day, "late_points_per_day")
        most = number(syllabus.late_points_max, "late_points_max")
        percent -= min(per_day * item.days_late, most)
    return max(percent, Fraction(0))


def category_percent(student: Student, category: Category, syllabus: Syllabus) -> tuple[Decimal | None, list[str], int]:
    """(the category's cut percentage, the items dropped, how many were kept) for ``student``."""
    scored = [(item_percent(item, syllabus), item.name) for item in student.items if item.category == category.name]
    if not scored:
        return None, [], 0
    order = sorted(range(len(scored)), key=lambda index: (scored[index][0], scored[index][1]))
    droppable = max(len(scored) - 1, 0)
    dropped = {order[index] for index in range(min(category.drop_lowest, droppable))}
    kept = [percent for index, (percent, _) in enumerate(scored) if index not in dropped]
    mean = sum(kept, Fraction(0)) / len(kept)
    return cut(mean), sorted(scored[index][1] for index in dropped), len(kept)


def final_percent(cut_percents: list[Decimal], syllabus: Syllabus) -> Decimal:
    """The weighted mean of the cut category percentages, rounded half up to 2 decimals."""
    total = sum(
        (Fraction(value) * number(category.weight, "weight") for value, category in zip(cut_percents, syllabus.categories, strict=True)),
        Fraction(0),
    )
    return round_half_up(total / HUNDRED)


def letter_for(percent: Decimal, syllabus: Syllabus) -> Letter:
    """The letter ``percent`` earns: the highest cutoff it reaches, else F."""
    for cutoff in syllabus.cutoffs:
        if Fraction(percent) >= number(cutoff.minimum, f"cutoff {cutoff.letter.value}"):
            return cutoff.letter
    return Letter.F


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sources_sha256(syllabus_text: str, gradebook_text: str) -> str:
    """One hash over both source files, as the receipt and the answer key record them."""
    return sha256_text(f"{sha256_text(syllabus_text)}:{sha256_text(gradebook_text)}")


def inside(workspace: Path, name: str) -> Path:
    """The path ``name`` names inside ``workspace``; it may not leave it."""
    relative = Path(name)
    root = Path(workspace).resolve()
    path = (root / relative).resolve()
    if relative.is_absolute() or ".." in relative.parts or not path.is_relative_to(root) or path == root:
        raise RuleError(f"{name!r} must name a file inside the workspace")
    return path


def read_text(workspace: Path, name: str) -> str:
    path = inside(workspace, name)
    if not path.is_file():
        raise RuleError(f"no file at {name}")
    return path.read_text(encoding="utf-8")


def load_sources(workspace: Path, syllabus_name: str, gradebook_name: str) -> tuple[Syllabus, list[Student], str]:
    """The syllabus, the students and the hash of both files."""
    syllabus_text = read_text(workspace, syllabus_name)
    gradebook_text = read_text(workspace, gradebook_name)
    try:
        syllabus = read_syllabus_data(json.loads(syllabus_text))
        students = read_gradebook_data(json.loads(gradebook_text), syllabus)
    except json.JSONDecodeError as error:
        raise RuleError(f"not JSON: {error}") from error
    return syllabus, students, sources_sha256(syllabus_text, gradebook_text)
