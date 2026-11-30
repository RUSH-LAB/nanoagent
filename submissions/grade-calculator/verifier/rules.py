"""The grading rules, recomputed from the source files alone.

This is the verifier's own reading of the syllabus and the gradebook: it shares no code with the
plugin, so a tool and the check of that tool can never be wrong in the same way. Every number is an
exact Fraction; a category percentage is cut toward zero to PLACES decimals and the final
percentage is built from those cut values, as the task's rules say.
"""

import hashlib
import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

PLACES = 6
CUT = Decimal(1).scaleb(-PLACES)
CENT = Decimal("0.01")
HUNDRED = Fraction(100)
GRADES = ("A", "B", "C", "D")


def number(value):
    """``value`` as an exact Fraction, or None when it is not a decimal string."""
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return Fraction(Decimal(value.strip()))
    except (ArithmeticError, ValueError):
        return None


def decimals(value, places):
    """True when ``value`` is a decimal string written with exactly ``places`` decimals."""
    if not isinstance(value, str):
        return False
    body = value[1:] if value[:1] in "+-" else value
    whole, dot, rest = body.partition(".")
    return bool(whole) and whole.isdigit() and dot == "." and len(rest) == places and rest.isdigit()


def cut6(value):
    """``value`` cut toward zero to PLACES decimals, by integer arithmetic."""
    return Decimal(int(value * 10**PLACES)).scaleb(-PLACES).quantize(CUT)


def round2(value):
    """``value`` to 2 decimals, ties away from zero, decided on the exact value."""
    scaled = Fraction(value) * 100
    whole, rest = divmod(abs(scaled.numerator), scaled.denominator)
    if 2 * rest >= scaled.denominator:
        whole += 1
    return Decimal(-whole if scaled < 0 else whole).scaleb(-2).quantize(CENT)


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sources_sha256(syllabus_text, gradebook_text):
    return sha256_text(f"{sha256_text(syllabus_text)}:{sha256_text(gradebook_text)}")


def read_text(workspace, name):
    """(the file's text, None) or (None, why it cannot be read). ``name`` may not leave the workspace."""
    if not isinstance(name, str) or not name:
        return None, f"{name!r} is not a file name"
    relative = Path(name)
    root = Path(workspace).resolve()
    path = (root / relative).resolve()
    if relative.is_absolute() or ".." in relative.parts or not path.is_relative_to(root) or path == root:
        return None, f"{name!r} must name a file inside the workspace"
    if not path.is_file():
        return None, f"no file at {name}"
    if path.stat().st_size > 4_000_000:
        return None, f"{name} is too large to read"
    try:
        return path.read_text(encoding="utf-8"), None
    except (ValueError, OSError):
        return None, f"{name} is not text"


def parse_syllabus(data):
    """(the syllabus as plain values, None) or (None, what is wrong with it)."""
    if not isinstance(data, dict):
        return None, "a syllabus is a JSON object"
    if not isinstance(data.get("course"), str) or not data["course"]:
        return None, "a syllabus names its course"
    categories = data.get("categories")
    if not isinstance(categories, list) or not categories:
        return None, "a syllabus names at least one category"
    made, names, total = [], set(), Fraction(0)
    for entry in categories:
        if not isinstance(entry, dict) or not isinstance(entry.get("name"), str) or not entry["name"]:
            return None, "every category has a name"
        if entry["name"] in names:
            return None, f"category {entry['name']!r} is named twice"
        weight = number(entry.get("weight"))
        if weight is None or weight < 0:
            return None, f"{entry['name']}: weight must be a decimal string of 0 or more"
        drop = entry.get("drop_lowest", 0)
        if not isinstance(drop, int) or isinstance(drop, bool) or drop < 0:
            return None, f"{entry['name']}: drop_lowest must be 0 or more"
        names.add(entry["name"])
        total += weight
        made.append({"name": entry["name"], "weight": weight, "drop_lowest": drop})
    if total != HUNDRED:
        return None, f"the categories' weights total {total}, not 100"
    cutoffs = data.get("cutoffs")
    if not isinstance(cutoffs, dict) or set(cutoffs) != set(GRADES):
        return None, "cutoffs names exactly A, B, C and D"
    values = []
    for letter in GRADES:
        value = number(cutoffs[letter])
        if value is None:
            return None, f"cutoff {letter} must be a decimal string"
        values.append(value)
    if values != sorted(values, reverse=True) or len(set(values)) != len(values):
        return None, "the cutoffs must fall strictly from A to D"
    per_day, most = number(data.get("late_points_per_day")), number(data.get("late_points_max"))
    if per_day is None or most is None or per_day < 0 or most < 0:
        return None, "late_points_per_day and late_points_max must be decimal strings of 0 or more"
    return {
        "course": data["course"],
        "categories": made,
        "late_points_per_day": per_day,
        "late_points_max": most,
        "cutoffs": list(zip(GRADES, values, strict=True)),
    }, None


def parse_gradebook(data, syllabus):
    """(the students as plain values, None) or (None, what is wrong with the gradebook)."""
    if not isinstance(data, dict) or not isinstance(data.get("students"), list) or not data["students"]:
        return None, "a gradebook holds a students list with at least one student"
    known = {entry["name"] for entry in syllabus["categories"]}
    made, seen = [], set()
    for entry in data["students"]:
        if not isinstance(entry, dict) or not isinstance(entry.get("student"), str) or not entry["student"].strip():
            return None, "every student has a name"
        name = entry["student"]
        if name in seen:
            return None, f"student {name!r} appears twice"
        seen.add(name)
        if not isinstance(entry.get("items"), list):
            return None, f"{name}: items must be a list"
        items = []
        for item in entry["items"]:
            if not isinstance(item, dict) or item.get("category") not in known:
                return None, f"{name}: every item names one of the syllabus's categories"
            if not isinstance(item.get("name"), str) or not item["name"]:
                return None, f"{name}: every item has a name"
            days = item.get("days_late", 0)
            if not isinstance(days, int) or isinstance(days, bool) or days < 0:
                return None, f"{name}/{item['name']}: days_late must be 0 or more"
            possible = number(item.get("possible"))
            if possible is None or possible <= 0:
                return None, f"{name}/{item['name']}: possible must be a decimal string of more than 0"
            earned = None
            if item.get("earned") is not None:
                earned = number(item["earned"])
                if earned is None or earned < 0:
                    return None, f"{name}/{item['name']}: earned must be a decimal string of 0 or more"
            items.append({"category": item["category"], "name": item["name"], "earned": earned, "possible": possible, "days_late": days})
        made.append({"student": name, "items": items})
    return made, None


def load(workspace, syllabus_name, gradebook_name):
    """(the syllabus, the students, the source hash, None) or (None, None, None, what is wrong)."""
    syllabus_text, problem = read_text(workspace, syllabus_name)
    if problem:
        return None, None, None, problem
    gradebook_text, problem = read_text(workspace, gradebook_name)
    if problem:
        return None, None, None, problem
    try:
        syllabus_data, gradebook_data = json.loads(syllabus_text), json.loads(gradebook_text)
    except (ValueError, RecursionError) as error:
        return None, None, None, f"a source file is not JSON: {error}"
    syllabus, problem = parse_syllabus(syllabus_data)
    if problem:
        return None, None, None, f"{syllabus_name}: {problem}"
    students, problem = parse_gradebook(gradebook_data, syllabus)
    if problem:
        return None, None, None, f"{gradebook_name}: {problem}"
    return syllabus, students, sources_sha256(syllabus_text, gradebook_text), None


def item_percent(item, syllabus):
    """The item's percentage after its late penalty, in percentage points, never below 0."""
    earned = Fraction(0) if item["earned"] is None else item["earned"]
    percent = HUNDRED * earned / item["possible"]
    if item["days_late"]:
        percent -= min(syllabus["late_points_per_day"] * item["days_late"], syllabus["late_points_max"])
    return max(percent, Fraction(0))


def category_percent(student, category, syllabus):
    """(the cut percentage or None, the dropped item names, how many were kept)."""
    scored = [(item_percent(item, syllabus), item["name"]) for item in student["items"] if item["category"] == category["name"]]
    if not scored:
        return None, [], 0
    order = sorted(range(len(scored)), key=lambda index: (scored[index][0], scored[index][1]))
    dropped = {order[index] for index in range(min(category["drop_lowest"], max(len(scored) - 1, 0)))}
    kept = [percent for index, (percent, _) in enumerate(scored) if index not in dropped]
    return cut6(sum(kept, Fraction(0)) / len(kept)), sorted(scored[index][1] for index in dropped), len(kept)


def letter_for(percent, syllabus):
    """The letter the rounded ``percent`` earns: the highest cutoff it reaches, else F."""
    for letter, minimum in syllabus["cutoffs"]:
        if Fraction(percent) >= minimum:
            return letter
    return "F"


def expected(syllabus, students):
    """What every student's answer must be: their cut category values, percentage, letter and whether
    a category has no item for them."""
    answers = {}
    for student in students:
        categories, incomplete = {}, False
        for category in syllabus["categories"]:
            percent, dropped, kept = category_percent(student, category, syllabus)
            categories[category["name"]] = {"percent": percent, "dropped": dropped, "kept": kept}
            incomplete = incomplete or percent is None
        if incomplete:
            answers[student["student"]] = {"incomplete": True, "categories": categories, "percent": None, "letter": None}
            continue
        total = sum(
            (Fraction(categories[category["name"]]["percent"]) * category["weight"] for category in syllabus["categories"]),
            Fraction(0),
        )
        final = round2(total / HUNDRED)
        answers[student["student"]] = {
            "incomplete": False,
            "categories": categories,
            "percent": str(final),
            "letter": letter_for(final, syllabus),
        }
    return answers
