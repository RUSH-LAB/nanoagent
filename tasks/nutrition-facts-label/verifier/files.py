"""Saved label files: where save_label puts a recipe's label, and reading one back strictly."""

import json
import re
import unicodedata
from pathlib import Path

from .checks import finite

FOLDER = "labels"
MOST_NAMED = 4  # differing fields a message names
MOST_SLUG = 60
MOST_BYTES = 64 * 1024  # a saved label is about 1.5 KB
LABEL_KEYS = ("name", "servings", "serving_size_g", "calories", "rows")
ROW_KEYS = ("nutrient", "amount", "less_than", "dv")


def slug(name):
    """The file name a recipe's label is saved under: its words in lowercase ASCII, joined by '-'."""
    letters = "".join(char for char in unicodedata.normalize("NFKD", name) if char.isascii())
    words = re.findall(r"[a-z0-9]+", letters.lower())
    return "-".join(words)[:MOST_SLUG].strip("-") or "recipe"


def label_path(name):
    return f"{FOLDER}/{slug(name)}.json"


def label_json(value):
    """A contract SaveLabelInput or LabelOutput as the JSON save_label writes (no path)."""
    return {
        "name": value.name,
        "servings": value.servings,
        "serving_size_g": value.serving_size_g,
        "calories": value.calories,
        "rows": [
            {"nutrient": row.nutrient.value, "amount": row.amount, "less_than": row.less_than, "dv": row.dv}
            for row in value.rows
        ],
    }


def whole_number(value):
    return isinstance(value, int) and not isinstance(value, bool)


def shape_problem(label):
    """What keeps a parsed file from being a label as save_label writes one, or None."""
    if not isinstance(label, dict) or sorted(label) != sorted(LABEL_KEYS):
        return f"it must be a JSON object with exactly {', '.join(LABEL_KEYS)}"
    if not isinstance(label["name"], str):
        return "name is not text"
    for key in ("servings", "serving_size_g", "calories"):
        if not whole_number(label[key]):
            return f"{key} is not a whole number"
    if not isinstance(label["rows"], list):
        return "rows is not a list"
    for number, row in enumerate(label["rows"], 1):
        if not isinstance(row, dict) or sorted(row) != sorted(ROW_KEYS):
            return f"row {number} must be an object with exactly {', '.join(ROW_KEYS)}"
        if not isinstance(row["nutrient"], str) or not isinstance(row["less_than"], bool):
            return f"row {number}'s nutrient must be text and less_than true or false"
        if finite(row["amount"]) is None:
            return f"row {number}'s amount is not a finite number"
        if row["dv"] is not None and not whole_number(row["dv"]):
            return f"row {number}'s dv is not a whole number or null"
    return None


def read_label(workspace, path, expected):
    """(the label saved at ``expected`` in ``workspace``, None) or (None, why it cannot be read), when the
    submitted ``path`` is ``expected``."""
    if path != expected:
        return (
            None,
            f"path is {path!r}, not {expected!r}, where save_label saves this recipe's label: submit the path it returned",
        )
    root = Path(workspace).resolve()
    file = root / expected
    if not file.resolve().is_relative_to(root):
        return None, f"{expected} leads outside the workspace"
    if not file.is_file():
        return None, f"no file at {expected}: call save_label before submitting"
    if file.stat().st_size > MOST_BYTES:
        return None, f"{expected} holds {file.stat().st_size} bytes, more than a label's {MOST_BYTES}"
    try:
        label = json.loads(file.read_text(encoding="utf-8"))
    except (ValueError, RecursionError):
        return None, f"{expected} is not JSON"
    problem = shape_problem(label)
    if problem:
        return None, f"{expected} is not a saved label: {problem}"
    return label, None


def same(first, second):
    if isinstance(first, bool) or isinstance(second, bool):
        return type(first) is type(second) and first == second
    if isinstance(first, int | float) and isinstance(second, int | float):
        return finite(first) is not None and finite(first) == finite(second)
    return type(first) is type(second) and first == second


def named(fields):
    """Fields for a message: "calories, rows[3].amount", the first few and how many more."""
    shown = ", ".join(fields[:MOST_NAMED])
    return shown + (f" and {len(fields) - MOST_NAMED} more" if len(fields) > MOST_NAMED else "")


def differences(saved, submitted):
    """The fields in which two labels (label_json form) differ, e.g. ["calories", "rows[3].amount"]."""
    found = [key for key in LABEL_KEYS[:4] if not same(saved[key], submitted[key])]
    if len(saved["rows"]) != len(submitted["rows"]):
        return [*found, f"rows ({len(saved['rows'])} saved, {len(submitted['rows'])} submitted)"]
    for number, (first, second) in enumerate(zip(saved["rows"], submitted["rows"])):
        found += [f"rows[{number}].{key}" for key in ROW_KEYS if not same(first[key], second[key])]
    return found
