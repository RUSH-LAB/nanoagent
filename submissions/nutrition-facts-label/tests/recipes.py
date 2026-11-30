"""Recipes the tests share, and helpers that run the tools and the verifier as NanoAgent does: every
value built into its contract class from JSON (slimconfig.build_output)."""

from __future__ import annotations

import json
from pathlib import Path

from slimconfig import build_output, plain_output

import verifier
from contract import LabelOutput, PinnedLabelOutput, RecipeInput, SaveLabelInput
from plugin import pin_label, save_label

TASK = "make-nutrition-label"


def line(ingredient: str, amount: float, unit: str) -> dict:
    return {"ingredient": ingredient, "amount": amount, "unit": unit}


PANCAKES = {
    "name": "Buttermilk-free pancakes",
    "servings": 4,
    "ingredients": [
        line("all_purpose_flour", 1.5, "cup"),
        line("egg", 2, "piece"),
        line("whole_milk", 1.25, "cup"),
        line("butter_salted", 2, "tbsp"),
        line("granulated_sugar", 1, "tbsp"),
        line("baking_powder", 3.5, "tsp"),
        line("salt", 0.25, "tsp"),
    ],
}
# 1 lb and 28 oz, and salt on two lines.
CHILI = {
    "name": "Beef and tomato chili",
    "servings": 6,
    "ingredients": [
        line("ground_beef", 1, "lb"),
        line("tomato", 28, "oz"),
        line("onion", 1, "piece"),
        line("garlic", 3, "piece"),
        line("olive_oil", 1, "tbsp"),
        line("salt", 1, "tsp"),
        line("salt", 0.5, "tsp"),
    ],
}
# Total fat exactly 0.5 g, one serving.
SALAD = {
    "name": "Spinach tomato salad",
    "servings": 1,
    "ingredients": [line("spinach", 2, "cup"), line("tomato", 1, "piece"), line("onion", 2, "tbsp")],
}
# Sodium exactly 140 mg and cholesterol exactly 5 mg per serving.
SOUP = {
    "name": "Creamed spinach soup",
    "servings": 2,
    "ingredients": [line("whole_milk", 100, "g"), line("spinach", 300, "g"), line("canola_oil", 1, "tbsp")],
}
# Ties: 237.5 g, 6.5 g fat, 87.5 mg sodium and 40.5 g carbohydrate per serving.
HONEY_MILK = {
    "name": "Honey milk",
    "servings": 2,
    "ingredients": [line("whole_milk", 400, "g"), line("honey", 75, "g")],
}
# Total carbohydrate exactly 0.5 g per serving.
EGG_BITES = {
    "name": "Cheddar egg bites",
    "servings": 4,
    "ingredients": [line("egg", 2, "piece"), line("cheddar_cheese", 100, "g"), line("salt", 0.25, "tsp")],
}
# 12 servings: per-serving amounts that are no finite decimal.
MUFFINS = {
    "name": "Banana oat muffins",
    "servings": 12,
    "ingredients": [
        line("all_purpose_flour", 1.5, "cup"),
        line("rolled_oats", 1, "cup"),
        line("banana", 3, "piece"),
        line("brown_sugar", 0.5, "cup"),
        line("canola_oil", 0.33, "cup"),
        line("egg", 1, "piece"),
        line("baking_soda", 1, "tsp"),
        line("salt", 0.5, "tsp"),
        line("vanilla_extract", 1, "tsp"),
    ],
}
RECIPES = [PANCAKES, CHILI, SALAD, SOUP, HONEY_MILK, EGG_BITES, MUFFINS]


def pinned(recipe: dict, workspace: Path) -> dict:
    """pin_label's output as NanoAgent pins it, from a scratch folder of its own."""
    scratch = workspace / "reference-scratch"
    scratch.mkdir(exist_ok=True)
    return json.loads(json.dumps(plain_output(pin_label(build_output(recipe, RecipeInput), scratch))))


def label_of(reference: dict) -> dict:
    """The label the reference declares, as save_label's input."""
    keys = ("name", "servings", "serving_size_g", "calories", "rows")
    return json.loads(json.dumps({key: reference[key] for key in keys}))


def save(label: dict, workspace: Path) -> dict:
    """save_label's output, through JSON as an agent sees it."""
    return json.loads(json.dumps(plain_output(save_label(build_output(label, SaveLabelInput), workspace))))


def gold(recipe: dict, workspace: Path) -> tuple[dict, dict]:
    """(the reference, the right submission saved by save_label) for a recipe."""
    reference = pinned(recipe, workspace)
    return reference, save(label_of(reference), workspace)


def judge(recipe: dict, submission: dict, reference: dict | None, workspace: Path) -> dict:
    """The task verdict, with every value built into its contract class as NanoAgent's sandbox does."""
    return verifier.verify_task(
        TASK,
        build_output(recipe, RecipeInput),
        build_output(submission, LabelOutput),
        None if reference is None else build_output(reference, PinnedLabelOutput),
        str(workspace),
    )


def failing(verdict: dict) -> list[str]:
    return [entry["id"] for entry in verdict["details"]["checks"] if entry["ok"] is not True]


def row(rows: list[dict], nutrient: str) -> dict:
    return next(item for item in rows if item["nutrient"] == nutrient)
