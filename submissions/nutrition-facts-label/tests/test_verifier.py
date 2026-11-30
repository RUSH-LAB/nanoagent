"""The make-nutrition-label verdict on right, wrong, missing, malformed and boundary submissions."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest
from recipes import (
    CHILI,
    EGG_BITES,
    HONEY_MILK,
    MUFFINS,
    PANCAKES,
    RECIPES,
    SALAD,
    SOUP,
    failing,
    gold,
    judge,
    label_of,
    pinned,
    row,
    save,
)

from verifier.fda import ORDER

GATES = [
    "reference",
    "reference-data",
    "reference-amounts",
    "reference-rounding",
    "echo",
    "saved-file",
    "file-matches",
    "rows-shape",
]


def with_row(label: dict, nutrient: str, **changes) -> dict:
    return {**label, "rows": [{**item, **changes} if item["nutrient"] == nutrient else item for item in label["rows"]]}


def saved_wrong(recipe: dict, workspace: Path, change) -> tuple[dict, dict]:
    """(the reference, a wrong label the agent saved with save_label and submitted as returned)."""
    reference = pinned(recipe, workspace)
    return reference, save(change(label_of(reference)), workspace)


# Correct


@pytest.mark.parametrize("recipe", RECIPES, ids=[recipe["name"] for recipe in RECIPES])
def test_correct_gold_label_is_valid(tmp_path: Path, recipe: dict) -> None:
    reference, submission = gold(recipe, tmp_path)
    verdict = judge(recipe, submission, reference, tmp_path)
    assert verdict["valid"] is True and verdict["score"] == 1.0, verdict["message"]
    assert len(verdict["details"]["checks"]) == 20 and not failing(verdict)
    assert verdict["message"].startswith("All 20 checks hold")


def test_correct_a_later_save_replaces_an_earlier_one(tmp_path: Path) -> None:
    reference = pinned(PANCAKES, tmp_path)
    save(with_row(label_of(reference), "protein_g", amount=99), tmp_path)
    submission = save(label_of(reference), tmp_path)
    assert judge(PANCAKES, submission, reference, tmp_path)["valid"] is True


def test_correct_whole_amounts_may_be_written_as_ints(tmp_path: Path) -> None:
    reference, submission = gold(PANCAKES, tmp_path)
    rows = [{**item, "amount": int(item["amount"])} for item in submission["rows"]]
    assert judge(PANCAKES, {**submission, "rows": rows}, reference, tmp_path)["valid"] is True


# Incorrect


def test_incorrect_unrounded_amount_fails_its_row_only(tmp_path: Path) -> None:
    # Pancakes have 11.07381 g fat per serving: 5 g or more, so the nearest 1 g, 11.
    reference, submission = saved_wrong(PANCAKES, tmp_path, lambda label: with_row(label, "total_fat_g", amount=11.07))
    verdict = judge(PANCAKES, submission, reference, tmp_path)
    assert verdict["valid"] is False and failing(verdict) == ["row:total_fat_g"]
    assert verdict["score"] == pytest.approx(11 / 12)
    assert verdict["message"] == (
        "row:total_fat_g: total_fat_g is declared 11.07 g, expected 11 g: 11.07381 g per serving is 5 g or more: nearest 1 g"
    )


@pytest.mark.parametrize("nutrient", ORDER)
def test_incorrect_each_row_is_checked(tmp_path: Path, nutrient: str) -> None:
    reference = pinned(PANCAKES, tmp_path)
    wrong = row(reference["rows"], nutrient)["amount"] + 1
    submission = save(with_row(label_of(reference), nutrient, amount=wrong), tmp_path)
    verdict = judge(PANCAKES, submission, reference, tmp_path)
    assert failing(verdict) == [f"row:{nutrient}"] and verdict["score"] == pytest.approx(11 / 12)


def test_incorrect_dv_from_the_unrounded_amount(tmp_path: Path) -> None:
    # Cholesterol 115.89 mg declares 115 mg: 115 / 300 = 38.3 % -> 38; from 115.89 it would be 39.
    reference, submission = saved_wrong(PANCAKES, tmp_path, lambda label: with_row(label, "cholesterol_mg", dv=39))
    verdict = judge(PANCAKES, submission, reference, tmp_path)
    assert failing(verdict) == ["row:cholesterol_mg"]
    assert "dv is 39, expected 38: dv = 115 / 300 x 100 = about 38.333333, nearest 1" in verdict["message"]


def test_incorrect_dv_of_a_declared_half_gram(tmp_path: Path) -> None:
    # Muffins: saturated fat 0.7047 g declares 0.5 g, 2.5 % -> 3; the unrounded amount gives 4.
    reference, submission = saved_wrong(MUFFINS, tmp_path, lambda label: with_row(label, "saturated_fat_g", dv=4))
    assert failing(judge(MUFFINS, submission, reference, tmp_path)) == ["row:saturated_fat_g"]


def test_incorrect_calories_and_serving_size(tmp_path: Path) -> None:
    reference, submission = saved_wrong(
        PANCAKES, tmp_path, lambda label: {**label, "calories": 318, "serving_size_g": 162}
    )
    verdict = judge(PANCAKES, submission, reference, tmp_path)
    assert failing(verdict) == ["serving-size", "calories"] and verdict["score"] == pytest.approx(10 / 12)
    assert "162.75 g per serving, nearest 1 g" in verdict["message"]


def test_incorrect_rows_in_another_order(tmp_path: Path) -> None:
    reference, submission = gold(PANCAKES, tmp_path)
    verdict = judge(PANCAKES, {**submission, "rows": submission["rows"][::-1]}, reference, tmp_path)
    assert failing(verdict) == ["file-matches", "rows-shape"] and verdict["score"] == 0.0


def test_incorrect_extra_row(tmp_path: Path) -> None:
    reference, submission = gold(PANCAKES, tmp_path)
    verdict = judge(PANCAKES, {**submission, "rows": [*submission["rows"], submission["rows"][0]]}, reference, tmp_path)
    assert "rows-shape" in failing(verdict) and verdict["valid"] is False and verdict["score"] == 0.0


def test_incorrect_file_tampered_after_saving(tmp_path: Path) -> None:
    reference, submission = gold(PANCAKES, tmp_path)
    file = tmp_path / submission["path"]
    file.write_text(json.dumps(with_row(json.loads(file.read_text()), "sodium_mg", amount=700)))
    verdict = judge(PANCAKES, submission, reference, tmp_path)
    assert failing(verdict) == ["file-matches"] and verdict["score"] == 0.0
    assert "rows[4].amount" in verdict["message"]


def test_incorrect_submission_disagrees_with_the_file(tmp_path: Path) -> None:
    reference, submission = gold(PANCAKES, tmp_path)
    verdict = judge(PANCAKES, {**submission, "calories": 310}, reference, tmp_path)
    assert failing(verdict) == ["file-matches", "calories"] and verdict["score"] == 0.0
    assert verdict["message"].startswith(
        "file-matches: the submission differs from labels/buttermilk-free-pancakes.json in calories"
    )


@pytest.mark.parametrize("echo", [{"servings": 8}, {"name": "Pancakes"}])
def test_incorrect_echo_of_the_task(tmp_path: Path, echo: dict) -> None:
    reference, submission = saved_wrong(PANCAKES, tmp_path, lambda label: {**label, **echo})
    verdict = judge(PANCAKES, submission, reference, tmp_path)
    assert "echo" in failing(verdict) and verdict["valid"] is False and verdict["score"] == 0.0


def test_incorrect_label_of_another_recipe(tmp_path: Path) -> None:
    reference = pinned(PANCAKES, tmp_path)
    _, other = gold(SALAD, tmp_path)
    verdict = judge(PANCAKES, other, reference, tmp_path)
    assert verdict["valid"] is False and {"echo", "saved-file"} <= set(failing(verdict))


# Missing


def test_missing_file_when_save_label_was_never_called(tmp_path: Path) -> None:
    reference = pinned(PANCAKES, tmp_path)
    submission = {**label_of(reference), "path": "labels/buttermilk-free-pancakes.json"}
    verdict = judge(PANCAKES, submission, reference, tmp_path)
    assert failing(verdict) == ["saved-file", "file-matches"] and verdict["score"] == 0.0
    assert (
        verdict["message"]
        == "saved-file: no file at labels/buttermilk-free-pancakes.json: call save_label before submitting"
    )


def test_missing_reference(tmp_path: Path) -> None:
    _, submission = gold(PANCAKES, tmp_path)
    verdict = judge(PANCAKES, submission, None, tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.0
    assert verdict["message"].startswith("reference: No reference")
    assert all(entry["ok"] is None for entry in verdict["details"]["checks"] if entry["id"].startswith("row:"))


def test_missing_rows(tmp_path: Path) -> None:
    reference, submission = gold(PANCAKES, tmp_path)
    verdict = judge(PANCAKES, {**submission, "rows": submission["rows"][:9]}, reference, tmp_path)
    assert failing(verdict) == ["file-matches", "rows-shape", "row:protein_g"]
    assert "there is no protein_g row" in str(verdict["details"]["checks"])


def test_missing_every_row(tmp_path: Path) -> None:
    reference, submission = gold(PANCAKES, tmp_path)
    verdict = judge(PANCAKES, {**submission, "rows": []}, reference, tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.0
    assert set(failing(verdict)) == {"file-matches", "rows-shape", *(f"row:{nutrient}" for nutrient in ORDER)}


# Malformed


@pytest.mark.parametrize(
    "content",
    [
        "{not json",
        "[]",
        '{"name": "x"}',
        "",
        json.dumps(
            {
                "name": "x",
                "servings": 4,
                "serving_size_g": 1,
                "calories": 1,
                "rows": [{"nutrient": "total_fat_g", "amount": 1, "less_than": 1, "dv": 1}],
            }
        ),
        json.dumps({"name": "x", "servings": True, "serving_size_g": 1, "calories": 1, "rows": []}),
        '{"name": "x", "servings": 4, "serving_size_g": 1, "calories": 1, "rows": [{"nutrient": "total_fat_g", "amount": NaN, "less_than": false, "dv": 1}]}',
        " " * 70_000,
        "[" * 100_000,
    ],
)
def test_malformed_saved_file(tmp_path: Path, content: str) -> None:
    reference, submission = gold(PANCAKES, tmp_path)
    (tmp_path / submission["path"]).write_text(content)
    verdict = judge(PANCAKES, submission, reference, tmp_path)
    assert failing(verdict) == ["saved-file", "file-matches"] and verdict["valid"] is False


@pytest.mark.parametrize(
    "path", ["../labels/buttermilk-free-pancakes.json", "/etc/passwd", "labels", "", "labels/../../x.json"]
)
def test_malformed_path_outside_the_label_folder(tmp_path: Path, path: str) -> None:
    reference, submission = gold(PANCAKES, tmp_path)
    verdict = judge(PANCAKES, {**submission, "path": path}, reference, tmp_path)
    assert failing(verdict) == ["saved-file", "file-matches"] and "submit the path it returned" in verdict["message"]


def test_malformed_file_that_links_outside_the_workspace(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    reference, submission = gold(PANCAKES, workspace)
    outside = tmp_path / "outside.json"
    (workspace / submission["path"]).rename(outside)
    (workspace / submission["path"]).symlink_to(outside)
    verdict = judge(PANCAKES, submission, reference, workspace)
    assert "leads outside the workspace" in verdict["message"]


@pytest.mark.parametrize("amount", [math.nan, math.inf, -1.0, 1e300])
def test_malformed_submitted_numbers_never_raise(tmp_path: Path, amount: float) -> None:
    reference, submission = gold(PANCAKES, tmp_path)
    verdict = judge(PANCAKES, with_row(submission, "sodium_mg", amount=amount), reference, tmp_path)
    assert verdict["valid"] is False and "row:sodium_mg" in failing(verdict)
    json.dumps(verdict)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda ref: {**ref, "data_sha256": "0" * 64}, "reference-data: Reference error"),
        (
            lambda ref: {**ref, "per_serving": {**ref["per_serving"], "sodium_mg": "600"}},
            "reference-amounts: Reference error",
        ),
        (lambda ref: {**ref, "per_serving": {**ref["per_serving"], "sodium_mg": "lots"}}, "reference: Reference error"),
        (lambda ref: {**ref, "per_serving": {**ref["per_serving"], "sodium_mg": "1/0"}}, "reference: Reference error"),
        (lambda ref: {**ref, "servings": 8}, "reference: Reference error"),
        (lambda ref: {**ref, "lines": ref["lines"][:3]}, "reference: Reference error"),
        (
            lambda ref: {**ref, "calories": 330},
            "reference-rounding: Reference error: it declares calories 330, the rules give 320",
        ),
        (
            lambda ref: with_row(ref, "total_fat_g", amount=11.5),
            "reference-rounding: Reference error: it declares total_fat_g",
        ),
    ],
)
def test_malformed_reference_is_reported_as_a_reference_error(tmp_path: Path, change, message: str) -> None:
    reference, submission = gold(PANCAKES, tmp_path)
    verdict = judge(PANCAKES, submission, change(reference), tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.0
    assert verdict["message"].startswith(message), verdict["message"]


def test_malformed_reference_rejected_by_pin_label_verify_output(tmp_path: Path) -> None:
    from slimconfig import build_output

    import verifier
    from contract import PinnedLabelOutput, RecipeInput

    reference = pinned(PANCAKES, tmp_path)
    recipe = build_output(PANCAKES, RecipeInput)
    good = verifier.verify_output("pin_label", recipe, build_output(reference, PinnedLabelOutput), str(tmp_path))
    assert good["valid"] is True
    bad = with_row(reference, "sodium_mg", amount=680)
    verdict = verifier.verify_output("pin_label", recipe, build_output(bad, PinnedLabelOutput), str(tmp_path))
    assert verdict["valid"] is False and "Reference error" in verdict["message"]


# Boundary


@pytest.mark.parametrize(
    ("recipe", "nutrient", "wrong", "message"),
    [
        # Total fat exactly 0.5 g: 0.5 g to under 5 g, nearest 0.5 g (not 0).
        (SALAD, "total_fat_g", {"amount": 0, "dv": 0}, "0.5 g per serving is 0.5 g to under 5 g: nearest 0.5 g"),
        # Sodium exactly 140 mg: the 5-to-140 band, nearest 5 mg.
        (SOUP, "sodium_mg", {"amount": 150, "dv": 7}, "140 mg per serving is 5 mg to 140 mg: nearest 5 mg"),
        # Cholesterol exactly 5 mg: "less than 5 mg", whose DV counts as 0.
        (
            SOUP,
            "cholesterol_mg",
            {"amount": 5, "less_than": False, "dv": 2},
            "5 mg per serving is 2 mg to 5 mg: less than 5 mg",
        ),
        # Total carbohydrate exactly 0.5 g: "less than 1 g" (not 0).
        (
            EGG_BITES,
            "total_carbohydrate_g",
            {"amount": 0, "less_than": False, "dv": 0},
            "0.5 g per serving is 0.5 g to under 1 g: less than 1 g",
        ),
        # Ties go up: 6.5 g fat -> 7, 87.5 mg sodium -> 90, 40.5 g carbohydrate -> 41.
        (HONEY_MILK, "total_fat_g", {"amount": 6, "dv": 8}, "6.5 g per serving is 5 g or more: nearest 1 g"),
        (HONEY_MILK, "sodium_mg", {"amount": 85, "dv": 4}, "87.5 mg per serving is 5 mg to 140 mg: nearest 5 mg"),
        (
            HONEY_MILK,
            "total_carbohydrate_g",
            {"amount": 40, "dv": 15},
            "40.5 g per serving is 1 g or more: nearest 1 g",
        ),
    ],
)
def test_boundary_misdeclared_bound_or_tie(
    tmp_path: Path, recipe: dict, nutrient: str, wrong: dict, message: str
) -> None:
    reference, submission = saved_wrong(recipe, tmp_path, lambda label: with_row(label, nutrient, **wrong))
    verdict = judge(recipe, submission, reference, tmp_path)
    assert failing(verdict) == [f"row:{nutrient}"], verdict["message"]
    assert message in verdict["message"]


def test_boundary_serving_size_tie_and_oz_lb_lines(tmp_path: Path) -> None:
    reference, submission = saved_wrong(HONEY_MILK, tmp_path, lambda label: {**label, "serving_size_g": 237})
    verdict = judge(HONEY_MILK, submission, reference, tmp_path)
    assert failing(verdict) == ["serving-size"] and "237.5 g per serving, nearest 1 g" in verdict["message"]
    reference, submission = gold(CHILI, tmp_path)
    assert judge(CHILI, submission, reference, tmp_path)["valid"] is True


def test_boundary_verdict_is_deterministic(tmp_path: Path) -> None:
    reference, submission = saved_wrong(MUFFINS, tmp_path, lambda label: {**label, "calories": 0})
    submission = {**submission, "rows": submission["rows"][::-1]}
    first = judge(MUFFINS, submission, reference, tmp_path)
    assert json.dumps(first, sort_keys=True) == json.dumps(
        judge(MUFFINS, submission, reference, tmp_path), sort_keys=True
    )
    assert set(GATES) <= {entry["id"] for entry in first["details"]["checks"]}
