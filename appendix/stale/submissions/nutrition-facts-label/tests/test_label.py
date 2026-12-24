"""The reference (pin_label) and both implementations of the FDA rules, against values worked out by hand."""

from __future__ import annotations

import math
from fractions import Fraction
from pathlib import Path

import pytest
from recipes import CHILI, HONEY_MILK, MUFFINS, RECIPES, SALAD, SOUP, line, pinned, row
from slimconfig import build_output

import verifier
from contract import Nutrient, RecipeInput
from plugin import label as reference_rules
from plugin import pin_label
from verifier import fda

LT = "less than"  # marks an expected "less than" declaration below

# (rule, exact amount per serving, declared amount or (LT, amount)), each worked out from the rules as
# the task states them. Ties go up; each band's bound is tested on both sides.
RULE_CASES = [
    ("calories", "4.99", 0),
    ("calories", "5", 5),
    ("calories", "7.5", 10),
    ("calories", "47.5", 50),
    ("calories", "50", 50),
    ("calories", "50.4", 50),
    ("calories", "52.5", 50),
    ("calories", "54.99", 50),
    ("calories", "55", 60),
    ("fat", "0.49", 0),
    ("fat", "0.5", "0.5"),
    ("fat", "0.74", "0.5"),
    ("fat", "0.75", 1),
    ("fat", "2.25", "2.5"),
    ("fat", "4.74", "4.5"),
    ("fat", "4.75", 5),
    ("fat", "5", 5),
    ("fat", "5.49", 5),
    ("fat", "5.5", 6),
    ("cholesterol", "1.99", 0),
    ("cholesterol", "2", (LT, 5)),
    ("cholesterol", "3.5", (LT, 5)),
    ("cholesterol", "5", (LT, 5)),
    ("cholesterol", "5.01", 5),
    ("cholesterol", "7.49", 5),
    ("cholesterol", "7.5", 10),
    ("sodium", "4.99", 0),
    ("sodium", "5", 5),
    ("sodium", "7.5", 10),
    ("sodium", "137.5", 140),
    ("sodium", "140", 140),
    ("sodium", "141", 140),
    ("sodium", "142.5", 140),
    ("sodium", "144.99", 140),
    ("sodium", "145", 150),
    ("grams", "0.49", 0),
    ("grams", "0.5", (LT, 1)),
    ("grams", "0.99", (LT, 1)),
    ("grams", "1", 1),
    ("grams", "1.49", 1),
    ("grams", "1.5", 2),
    ("grams", "12.5", 13),
]
VERIFIER_RULES = {
    "calories": fda.CALORIES,
    "fat": fda.FAT,
    "cholesterol": fda.CHOLESTEROL,
    "sodium": fda.SODIUM,
    "grams": fda.GRAMS,
}


def expected_declaration(expected) -> tuple[Fraction, bool]:
    if isinstance(expected, tuple):
        return Fraction(expected[1]), True
    return Fraction(expected), False


def reference_declaration(rule: str, value: Fraction) -> tuple[Fraction, bool]:
    if rule == "calories":
        return reference_rules.calories(value), False
    declared = getattr(reference_rules, rule)(value)
    return declared.amount, declared.less_than


@pytest.mark.parametrize(("rule", "value", "expected"), RULE_CASES)
def test_boundary_both_rule_implementations_declare_the_hand_worked_value(rule: str, value: str, expected) -> None:
    want = expected_declaration(expected)
    assert reference_declaration(rule, Fraction(value)) == want
    assert fda.declare(Fraction(value), VERIFIER_RULES[rule]) == want


# (nutrient, declared amount, less_than, % DV): the declared amount over the Daily Value, nearest percent.
DV_CASES = [
    ("saturated_fat_g", "0.5", False, 3),  # 2.5 %: a tie goes up
    ("saturated_fat_g", "2.5", False, 13),  # 12.5 %
    ("total_fat_g", "0.5", False, 1),  # 0.64 %
    ("total_fat_g", "39", False, 50),
    ("cholesterol_mg", "5", True, 0),  # "less than 5 mg" counts as 0
    ("cholesterol_mg", "115", False, 38),  # 38.33 %
    ("sodium_mg", "2300", False, 100),
    ("total_carbohydrate_g", "1", True, 0),
    ("dietary_fiber_g", "7", False, 25),
    ("added_sugars_g", "1", False, 2),
    ("trans_fat_g", "1", False, None),
    ("total_sugars_g", "9", False, None),
    ("protein_g", "9", False, None),
]


@pytest.mark.parametrize(("nutrient", "amount", "less_than", "dv"), DV_CASES)
def test_boundary_percent_daily_value_from_the_declared_amount(nutrient, amount, less_than, dv) -> None:
    declared = reference_rules.Declared(Fraction(amount), less_than)
    assert reference_rules.percent(Nutrient(nutrient), declared) == dv
    assert fda.percent(nutrient, Fraction(amount), less_than) == dv


def test_correct_reference_matches_a_label_worked_by_hand(tmp_path: Path) -> None:
    # Spinach 2 cups = 60 g, tomato 1 piece = 123 g, onion 2 tbsp = 20 g; one serving of 203 g.
    # Each nutrient is grams x (amount per 100 g) / 100, summed over the three lines.
    reference = pinned(SALAD, tmp_path)
    exact = reference["per_serving"]
    assert exact["grams"] == "203"
    assert exact["calories_kcal"] == "43.94"  # 13.8 + 22.14 + 8
    assert exact["total_fat_g"] == "0.5"  # 0.234 + 0.246 + 0.02
    assert exact["sodium_mg"] == "54.35"  # 47.4 + 6.15 + 0.8
    assert exact["total_carbohydrate_g"] == "8.8307"  # 2.178 + 4.7847 + 1.868
    assert exact["dietary_fiber_g"] == "3.136"  # 1.32 + 1.476 + 0.34
    assert exact["protein_g"] == "3.0184"  # 1.716 + 1.0824 + 0.22
    assert (reference["serving_size_g"], reference["calories"]) == (203, 45)  # 43.94 is 5 to 50: nearest 5
    rows = reference["rows"]
    assert row(rows, "total_fat_g") == {"nutrient": "total_fat_g", "amount": 0.5, "less_than": False, "dv": 1}
    assert row(rows, "saturated_fat_g")["amount"] == 0  # 0.0809 g is under 0.5 g
    assert row(rows, "sodium_mg") == {"nutrient": "sodium_mg", "amount": 55, "less_than": False, "dv": 2}
    assert row(rows, "total_carbohydrate_g")["amount"] == 9 and row(rows, "total_carbohydrate_g")["dv"] == 3
    assert row(rows, "dietary_fiber_g")["dv"] == 11  # 3 / 28 = 10.7 %
    assert row(rows, "protein_g") == {"nutrient": "protein_g", "amount": 3, "less_than": False, "dv": None}


def test_boundary_ounces_pounds_and_a_repeated_line(tmp_path: Path) -> None:
    # 1 lb = 453.59237 g, 28 oz = 28 x 28.349523125 = 793.7866475 g, onion 110 g, garlic 3 x 3 g,
    # olive oil 13.5 g, salt 6 g + 3 g: 1388.8790175 g in 6 servings.
    reference = pinned(CHILI, tmp_path)
    assert [item["grams"] for item in reference["lines"]] == ["453.59237", "793.7866475", "110", "9", "13.5", "6", "3"]
    assert reference["per_serving"]["grams"] == "231.47983625"
    # Sodium: 453.59237 x 0.66 + 793.7866475 x 0.05 + 110 x 0.04 + 9 x 0.17 + 13.5 x 0.02 + 9 x 387.58
    # = 3833.480296575 mg, 638.9133827625 per serving: above 140, nearest 10 -> 640, 640 / 2300 = 27.8 %.
    assert reference["per_serving"]["sodium_mg"] == "638.9133827625"
    assert row(reference["rows"], "sodium_mg") == {"nutrient": "sodium_mg", "amount": 640, "less_than": False, "dv": 28}
    once = {**CHILI, "ingredients": [*CHILI["ingredients"][:5], line("salt", 1.5, "tsp")]}
    assert pinned(once, tmp_path)["per_serving"] == reference["per_serving"]


def test_boundary_recipes_that_land_on_bounds_and_ties(tmp_path: Path) -> None:
    soup = pinned(SOUP, tmp_path)  # milk 100 g + spinach 300 g: 43 + 237 = 280 mg sodium, 10 mg cholesterol
    assert soup["per_serving"]["sodium_mg"] == "140" and soup["per_serving"]["cholesterol_mg"] == "5"
    assert row(soup["rows"], "sodium_mg")["amount"] == 140  # 140 is in the 5-to-140 band
    assert row(soup["rows"], "cholesterol_mg") == {
        "nutrient": "cholesterol_mg",
        "amount": 5,
        "less_than": True,
        "dv": 0,
    }
    honey = pinned(HONEY_MILK, tmp_path)  # milk 400 g + honey 75 g, 2 servings
    assert honey["serving_size_g"] == 238  # 237.5
    assert row(honey["rows"], "total_fat_g")["amount"] == 7  # 13 g / 2 = 6.5: 5 or more, nearest 1, tie up
    assert row(honey["rows"], "sodium_mg")["amount"] == 90  # (172 + 3) / 2 = 87.5: nearest 5, tie up
    assert row(honey["rows"], "total_carbohydrate_g")["amount"] == 41  # (19.2 + 61.8) / 2 = 40.5
    muffins = pinned(MUFFINS, tmp_path)  # 12 servings: amounts with no finite decimal
    assert muffins["per_serving"]["grams"] == "5414/75"
    # Saturated fat 0.7047 g declares 0.5 g, whose DV is 2.5 % -> 3 (from the unrounded amount it would be 4).
    assert row(muffins["rows"], "saturated_fat_g") == {
        "nutrient": "saturated_fat_g",
        "amount": 0.5,
        "less_than": False,
        "dv": 3,
    }


# One ingredient by weight, one serving: canola oil is 100 g fat per 100 g, tap water 4 mg sodium,
# whole milk 10 mg cholesterol, onion 40 kcal, cheddar 1.28 g carbohydrate.
SINGLE = [
    ("canola_oil", 0.49, "total_fat_g", 0, False),
    ("canola_oil", 0.5, "total_fat_g", 0.5, False),
    ("canola_oil", 2.25, "total_fat_g", 2.5, False),
    ("canola_oil", 4.75, "total_fat_g", 5, False),
    ("canola_oil", 5, "total_fat_g", 5, False),
    ("water", 3500, "sodium_mg", 140, False),
    ("water", 3525, "sodium_mg", 140, False),  # 141 mg: above 140, nearest 10
    ("water", 3562.5, "sodium_mg", 140, False),  # 142.5 mg
    ("water", 3437.5, "sodium_mg", 140, False),  # 137.5 mg: nearest 5, tie up
    ("water", 3625, "sodium_mg", 150, False),  # 145 mg
    ("whole_milk", 19.9, "cholesterol_mg", 0, False),  # 1.99 mg
    ("whole_milk", 20, "cholesterol_mg", 5, True),  # 2 mg
    ("whole_milk", 50, "cholesterol_mg", 5, True),  # 5 mg
    ("whole_milk", 55, "cholesterol_mg", 5, False),  # 5.5 mg
    ("cheddar_cheese", 39.0625, "total_carbohydrate_g", 1, True),  # 0.5 g
    ("cheddar_cheese", 78.125, "total_carbohydrate_g", 1, False),  # 1 g
    ("cheddar_cheese", 976.5625, "total_carbohydrate_g", 13, False),  # 12.5 g
]


@pytest.mark.parametrize(("ingredient", "grams", "nutrient", "amount", "less_than"), SINGLE)
def test_boundary_single_ingredient_recipes(tmp_path, ingredient, grams, nutrient, amount, less_than) -> None:
    reference = pinned({"name": "Test", "servings": 1, "ingredients": [line(ingredient, grams, "g")]}, tmp_path)
    declared = row(reference["rows"], nutrient)
    assert (declared["amount"], declared["less_than"]) == (amount, less_than)


@pytest.mark.parametrize(
    ("grams", "calories"),
    [(12.475, 0), (12.5, 5), (118.75, 50), (125, 50), (126, 50), (131.25, 50), (137.5, 60)],
)
def test_boundary_calories_around_50(tmp_path: Path, grams: float, calories: int) -> None:
    # Onion is 40 kcal per 100 g: 4.99, 5, 47.5, 50, 50.4, 52.5 and 55 kcal.
    reference = pinned({"name": "Onion", "servings": 1, "ingredients": [line("onion", grams, "g")]}, tmp_path)
    assert reference["calories"] == calories


MALFORMED = [
    ({"ingredients": [line("unicorn", 1, "g")]}, "unknown ingredient id"),
    ({"ingredients": [line("ground_beef", 1, "cup")]}, "ground_beef"),
    ({"ingredients": [line("egg", 1, "tbsp")]}, "egg"),
    ({"ingredients": [line("egg", 0, "piece")]}, "above 0"),
    ({"ingredients": [line("egg", -1, "piece")]}, "above 0"),
    ({"ingredients": [line("egg", math.nan, "piece")]}, "above 0"),
    ({"ingredients": [line("egg", math.inf, "piece")]}, "above 0"),
    ({"ingredients": [line("water", 101, "kg")]}, "100 kg"),
    ({"ingredients": [line("water", 60, "kg"), line("water", 41, "kg")]}, "100 kg"),
    ({"ingredients": []}, "1 to 10"),
    ({"ingredients": [line("egg", 1, "piece")] * 11}, "1 to 10"),
    ({"servings": 0}, "servings"),
    ({"servings": 101}, "servings"),
    ({"name": "  "}, "blank"),
    ({"name": "x" * 101}, "longer"),
    # 0.4999999 g of fat is declared 0, but measure_recipe shows 0.5 (6 decimals), which declares 0.5.
    ({"ingredients": [line("canola_oil", 0.4999999, "g")]}, "6-decimal"),
]


@pytest.mark.parametrize(("change", "message"), MALFORMED)
def test_malformed_recipes_are_refused_by_the_reference_and_verify_input(tmp_path, change, message) -> None:
    recipe = build_output({**SALAD, **change}, RecipeInput)
    with pytest.raises(ValueError, match=message):
        pin_label(recipe, tmp_path)
    verdict = verifier.verify_input("pin_label", recipe)
    assert verdict["valid"] is False and message in verdict["message"]


def test_correct_every_shared_recipe_is_a_valid_task(tmp_path: Path) -> None:
    for recipe in RECIPES:
        assert verifier.verify_input("pin_label", build_output(recipe, RecipeInput))["valid"] is True
        assert pinned(recipe, tmp_path)["data_sha256"]
