"""The data tools, measure_recipe and save_label, each with its verify_input and verify_output, and the
bundled table itself."""

from __future__ import annotations

import hashlib
import json
import re
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import pytest
from recipes import CHILI, PANCAKES, SALAD, label_of, line, pinned, save
from slimconfig import build_output, plain_output

import verifier
from contract import (
    IngredientInput,
    IngredientOutput,
    LabelOutput,
    ListIngredientsInput,
    MeasureRecipeInput,
    MeasureRecipeOutput,
    PinnedLabelOutput,
    RecipeInput,
    SaveLabelInput,
)
from plugin import get_ingredient, list_ingredients, measure_recipe, pin_label, save_label
from plugin.save import slug
from plugin.table import DATA
from verifier import files

ROOT = Path(__file__).resolve().parents[1]


def check_output(tool: str, given, made, workspace: Path) -> dict:
    """verify_output on a tool's output after a trip through JSON, as NanoAgent sends it."""
    output_class = type(made)
    made = build_output(json.loads(json.dumps(plain_output(made))), output_class)
    return verifier.verify_output(tool, given, made, str(workspace))


def test_correct_the_table_is_the_documented_one() -> None:
    raw = DATA.read_bytes()
    data = json.loads(raw, parse_float=Decimal)
    assert 35 <= len(data["ingredients"]) <= 45
    ids = [item["id"] for item in data["ingredients"]]
    assert len(set(ids)) == len(ids) and all(re.fullmatch(r"[a-z]+(?:_[a-z]+)*", item) for item in ids)
    for item in data["ingredients"]:
        per = item["per_100g"]
        numbers = [*per.values(), *item["portions"].values()]
        assert all(Decimal(value).as_tuple().exponent >= -2 and value >= 0 for value in numbers), item["id"]
        assert per["saturated_fat_g"] + per["trans_fat_g"] <= per["total_fat_g"], item["id"]
        assert per["dietary_fiber_g"] + per["total_sugars_g"] <= per["total_carbohydrate_g"], item["id"]
        assert per["added_sugars_g"] <= per["total_sugars_g"], item["id"]
        assert set(item["portions"]) <= {"cup", "tbsp", "tsp", "piece"}, item["id"]
        assert bool(item["piece"]) == ("piece" in item["portions"]), item["id"]
    # The README names the table's sha256, so a changed table shows.
    assert hashlib.sha256(raw).hexdigest() in (ROOT / "README.md").read_text(encoding="utf-8")


def test_correct_list_and_get_ingredients(tmp_path: Path) -> None:
    listed = list_ingredients(ListIngredientsInput(), tmp_path)
    assert listed.data_sha256 == hashlib.sha256(DATA.read_bytes()).hexdigest()
    assert listed.ingredients[0].id == "all_purpose_flour" and len(listed.ingredients) == 42
    assert check_output("list_ingredients", ListIngredientsInput(), listed, tmp_path)["valid"] is True
    egg = get_ingredient(IngredientInput(id="egg"), tmp_path)
    assert egg.per_100g.cholesterol_mg == 372 and egg.per_100g.total_fat_g == 9.51
    assert [(portion.unit.value, portion.grams) for portion in egg.portions] == [("cup", 243), ("piece", 50)]
    assert egg.piece == "1 large egg"
    assert check_output("get_ingredient", IngredientInput(id="egg"), egg, tmp_path)["valid"] is True


def test_incorrect_ingredient_outputs_are_refused(tmp_path: Path) -> None:
    listed = plain_output(list_ingredients(ListIngredientsInput(), tmp_path))
    listed["ingredients"] = listed["ingredients"][1:]
    made = build_output(listed, type(list_ingredients(ListIngredientsInput(), tmp_path)))
    assert verifier.verify_output("list_ingredients", ListIngredientsInput(), made, str(tmp_path))["valid"] is False
    egg = plain_output(get_ingredient(IngredientInput(id="egg"), tmp_path))
    egg["per_100g"]["sodium_mg"] = 140
    verdict = verifier.verify_output(
        "get_ingredient", IngredientInput(id="egg"), build_output(egg, IngredientOutput), str(tmp_path)
    )
    assert verdict["valid"] is False and "sodium_mg" in verdict["message"]


def test_malformed_unknown_ingredient_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="unknown ingredient id"):
        get_ingredient(IngredientInput(id="unicorn"), tmp_path)
    assert verifier.verify_input("get_ingredient", IngredientInput(id="unicorn"))["valid"] is False
    assert verifier.verify_input("get_ingredient", IngredientInput(id="egg"))["valid"] is True


def test_correct_look_up_ingredient_task_is_judged_as_its_tool(tmp_path: Path) -> None:
    given = IngredientInput(id="banana")
    made = build_output(plain_output(get_ingredient(given, tmp_path)), IngredientOutput)
    assert verifier.verify_task("look-up-ingredient", given, made, None, str(tmp_path))["valid"] is True
    other = build_output(plain_output(get_ingredient(IngredientInput(id="apple"), tmp_path)), IngredientOutput)
    assert verifier.verify_task("look-up-ingredient", given, other, None, str(tmp_path))["valid"] is False
    unknown = IngredientInput(id="unicorn")
    assert verifier.verify_task("look-up-ingredient", unknown, made, None, str(tmp_path))["valid"] is False


def test_correct_measure_recipe_totals_are_the_exact_sums_to_6_decimals(tmp_path: Path) -> None:
    given = build_output({"ingredients": PANCAKES["ingredients"]}, MeasureRecipeInput)
    made = measure_recipe(given, tmp_path)
    reference = pinned(PANCAKES, tmp_path)
    assert made.total_grams == 651  # 187.5 + 100 + 305 + 28.4 + 12.5 + 16.1 + 1.5
    for key, value in plain_output(made.totals).items():
        assert Fraction(repr(value)) == Fraction(reference["per_serving"][key]) * 4
    assert check_output("measure_recipe", given, made, tmp_path)["valid"] is True


def test_boundary_measure_recipe_rounds_half_up_at_6_decimals(tmp_path: Path) -> None:
    # 4 oz = 113.3980925 g exactly: the 7th decimal is a tie, which goes up (113.398092 to the even digit).
    given = build_output({"ingredients": [line("olive_oil", 4, "oz"), line("olive_oil", 1, "oz")]}, MeasureRecipeInput)
    made = measure_recipe(given, tmp_path)
    assert [item.grams for item in made.lines] == [113.398093, 28.349523]
    assert made.total_grams == 141.747616  # 141.747615625
    assert made.totals.total_fat_g == 141.747616
    assert check_output("measure_recipe", given, made, tmp_path)["valid"] is True


def test_incorrect_measure_recipe_output_is_refused(tmp_path: Path) -> None:
    given = build_output({"ingredients": CHILI["ingredients"]}, MeasureRecipeInput)
    made = plain_output(measure_recipe(given, tmp_path))
    made["totals"]["sodium_mg"] += 1
    verdict = verifier.verify_output("measure_recipe", given, build_output(made, MeasureRecipeOutput), str(tmp_path))
    assert verdict["valid"] is False and "sodium_mg" in verdict["message"]


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        ([line("salmon", 1, "cup")], "salmon"),
        ([line("unicorn", 1, "g")], "unknown ingredient id"),
        ([line("egg", 0, "piece")], "above 0"),
        ([line("water", 100.5, "kg")], "100 kg"),
        ([], "1 to 10"),
    ],
)
def test_malformed_measure_recipe_input_is_refused(tmp_path: Path, lines: list, message: str) -> None:
    given = build_output({"ingredients": lines}, MeasureRecipeInput)
    with pytest.raises(ValueError, match=message):
        measure_recipe(given, tmp_path)
    verdict = verifier.verify_input("measure_recipe", given)
    assert verdict["valid"] is False and message in verdict["message"]


def test_correct_save_label_writes_the_label_and_returns_it(tmp_path: Path) -> None:
    label = label_of(pinned(PANCAKES, tmp_path))
    output = save(label, tmp_path)
    assert output == {**label, "path": "labels/buttermilk-free-pancakes.json"}
    assert json.loads((tmp_path / output["path"]).read_text()) == label
    given = build_output(label, SaveLabelInput)
    assert verifier.verify_input("save_label", given)["valid"] is True
    assert (
        verifier.verify_output("save_label", given, build_output(output, LabelOutput), str(tmp_path))["valid"] is True
    )
    (tmp_path / output["path"]).write_text(json.dumps({**label, "calories": 1}))
    verdict = verifier.verify_output("save_label", given, build_output(output, LabelOutput), str(tmp_path))
    assert verdict["valid"] is False and "calories" in verdict["message"]


def broken(label: dict, index: int, **changes) -> dict:
    rows = [dict(item) for item in label["rows"]]
    rows[index].update(changes)
    return {**label, "rows": rows}


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda label: {**label, "rows": label["rows"][::-1]}, "in order"),
        (lambda label: {**label, "rows": label["rows"][:9]}, "in order"),
        (lambda label: {**label, "rows": [*label["rows"], label["rows"][0]]}, "in order"),
        (lambda label: broken(label, 0, less_than=True), "total_fat_g"),
        (lambda label: broken(label, 3, less_than=True, amount=2), "amount 5"),
        (lambda label: broken(label, 9, dv=12), "null"),
        (lambda label: broken(label, 4, dv=None), "whole percent"),
        (lambda label: broken(label, 5, amount=-1), "0 or above"),
        (lambda label: broken(label, 5, amount=float("nan")), "0 or above"),
        (lambda label: {**label, "servings": 0}, "servings"),
        (lambda label: {**label, "name": ""}, "blank"),
        (lambda label: {**label, "calories": -10}, "negative"),
    ],
)
def test_malformed_save_label_input_is_refused(tmp_path: Path, change, message: str) -> None:
    given = build_output(change(label_of(pinned(PANCAKES, tmp_path))), SaveLabelInput)
    with pytest.raises(ValueError, match=message):
        save_label(given, tmp_path)
    verdict = verifier.verify_input("save_label", given)
    assert verdict["valid"] is False and message in verdict["message"]
    assert not (tmp_path / "labels").exists()


@pytest.mark.parametrize(
    "name",
    [
        "Banana oat muffins",
        "  Crème brûlée!  ",
        "Mom's #1 chili (2024)",
        "蛋糕",
        "---",
        "İstanbul ﬁg ½ cake",
        "x" * 100,
    ],
)
def test_boundary_slug_in_the_plugin_and_the_verifier_agree(name: str) -> None:
    assert slug(name) == files.slug(name)
    assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug(name)) and len(slug(name)) <= 60


def test_correct_outputs_round_trip_through_slimconfig(tmp_path: Path) -> None:
    reference = pin_label(build_output(SALAD, RecipeInput), tmp_path)
    assert build_output(json.loads(json.dumps(plain_output(reference))), PinnedLabelOutput) == reference
    output = save_label(build_output(label_of(plain_output(reference)), SaveLabelInput), tmp_path)
    plain = json.loads(json.dumps(plain_output(output)))
    assert build_output(plain, LabelOutput) == output
    # A whole amount written as an int (2) is the float 2.0; an absent DV is null.
    plain["rows"][0]["amount"] = 2
    assert build_output(plain, LabelOutput).rows[0].amount == 2.0
    assert plain["rows"][2]["dv"] is None and build_output(plain, LabelOutput).rows[2].dv is None
    with pytest.raises(ValueError):
        build_output({**plain, "rows": [{**plain["rows"][0], "dv": "3%"}]}, LabelOutput)
