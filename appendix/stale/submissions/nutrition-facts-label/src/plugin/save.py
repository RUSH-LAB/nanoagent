"""save_label: writes the agent's label to labels/<slug>.json. It checks the label's shape and computes nothing."""

from __future__ import annotations

import json
import math
import re
import unicodedata
from pathlib import Path

from slimconfig import plain_output

from contract import LabelOutput, Nutrient, SaveLabelInput
from plugin.label import DAILY_VALUES, name_problem

FOLDER = "labels"
MOST_SLUG = 60
# What a "less than" declaration may say: cholesterol "less than 5 mg", the gram nutrients "less than 1 g".
LESS_THAN = {
    Nutrient.CHOLESTEROL_MG: 5,
    Nutrient.TOTAL_CARBOHYDRATE_G: 1,
    Nutrient.DIETARY_FIBER_G: 1,
    Nutrient.TOTAL_SUGARS_G: 1,
    Nutrient.ADDED_SUGARS_G: 1,
    Nutrient.PROTEIN_G: 1,
}


def slug(name: str) -> str:
    """The file name a recipe's label is saved under: its words, lowercase ASCII, joined by '-'."""
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii").lower()
    return "-".join(re.findall(r"[a-z0-9]+", plain))[:MOST_SLUG].strip("-") or "recipe"


def label_problem(label: SaveLabelInput) -> str | None:
    problem = name_problem(label.name, label.servings)
    if problem:
        return problem
    if label.serving_size_g < 0 or label.calories < 0:
        return "serving_size_g and calories must not be negative"
    order = list(Nutrient)
    if [row.nutrient for row in label.rows] != order:
        return f"rows must be the {len(order)} nutrients once each, in order: {', '.join(item.value for item in order)}"
    for row in label.rows:
        name = row.nutrient.value
        if not math.isfinite(row.amount) or row.amount < 0:
            return f"{name}: the amount must be a number 0 or above, not {row.amount!r}"
        if row.less_than and row.amount != LESS_THAN.get(row.nutrient):
            allowed = f"amount {LESS_THAN[row.nutrient]}" if row.nutrient in LESS_THAN else "no less_than declaration"
            return f"{name}: less_than is true, but {name} allows {allowed}"
        if row.nutrient in DAILY_VALUES and (row.dv is None or row.dv < 0):
            return f"{name}: dv must be a whole percent, 0 or above"
        if row.nutrient not in DAILY_VALUES and row.dv is not None:
            return f"{name}: dv must be null, {name} has no Daily Value"
    return None


def save_label(label: SaveLabelInput, workspace: Path) -> LabelOutput:
    problem = label_problem(label)
    if problem:
        raise ValueError(problem)
    root = workspace.resolve()
    path = root / FOLDER / f"{slug(label.name)}.json"
    if not path.resolve().is_relative_to(root):
        raise ValueError("the label must be saved inside the plugin workspace")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plain_output(label), indent=2) + "\n", encoding="utf-8")
    return LabelOutput(**vars(label), path=path.relative_to(root).as_posix())
