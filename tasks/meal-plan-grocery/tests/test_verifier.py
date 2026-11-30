from __future__ import annotations

import copy
import json
import random

import pytest
from expected import WEEKS, answer
from slimconfig import build_output, plain_output

import verifier
from contract import (
    ConvertInput,
    ConvertOutput,
    KeyOutput,
    RecipesInput,
    RecipesOutput,
    ShoppingOutput,
    Tool,
    UnitsInput,
    UnitsOutput,
    WeekInput,
    WeekOutput,
)
from plugin.grocery import convert_any, load_week, read_recipes, read_units, read_week

IDS = [
    "answer-key", "answer-key-rules", "submitted-week", "entries-shaped",
    "items-complete", "no-extra-items", "amounts-exact", "flags-exact",
]


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def key_json(week: str) -> dict:
    return plain_output(load_week(WeekInput(week=week)))


def judge(week: str, submitted: dict, key: dict | None = None, arguments: str | None = None) -> dict:
    reference = build_output(key_json(week) if key is None else key, KeyOutput)
    given = build_output({"week": arguments or week}, WeekInput)
    return verifier.verify_task("shop-week", given, build_output(submitted, ShoppingOutput), reference, ".")


def failing(verdict: dict) -> list[str]:
    return [entry["id"] for entry in verdict["details"]["constraints"] if entry["ok"] is False]


def item(submitted: dict, name: str) -> dict:
    return next(entry for entry in submitted["items"] if entry["ingredient"] == name)


def test_every_tool_resolves_to_a_module_with_both_checks() -> None:
    # The host calls verify_input and verify_output on every tool call; a missing one only fails a real run.
    assert set(verifier.TOOLS) == set(Tool)
    for module in verifier.TOOLS.values():
        assert callable(module.verify_input) and callable(module.verify_output)


@pytest.mark.parametrize("week", sorted(WEEKS))
def test_the_hand_derived_answer_holds_every_constraint(week: str) -> None:
    verdict = judge(week, answer(week))
    assert verdict["valid"] is True and verdict["score"] == 1.0, verdict["message"]
    assert [entry["id"] for entry in verdict["details"]["constraints"]] == IDS


def test_order_does_not_matter_and_the_message_names_the_outcome() -> None:
    submitted = answer("week-2.json")
    submitted["items"].reverse()
    submitted["flags"][2]["needed"].reverse()
    assert judge("week-2.json", submitted)["message"] == "All 8 checks hold: 6 items to buy and 3 flagged."


def test_each_tool_approves_its_own_real_output() -> None:
    week = build_output({"week": "week-1.json"}, WeekInput)
    names = build_output({"recipes": ["pancakes", "omelette"]}, RecipesInput)
    unit_names = build_output({"units": ["cup", "tbsp", "tsp", "g", "oz", "count", "l"]}, UnitsInput)
    conversions = build_output({"conversions": [{"amount": "1.5", "from_unit": "cup", "to_unit": "ml"}]}, ConvertInput)
    cases = [
        ("load_week", week, load_week(week), KeyOutput),
        ("read_week", week, read_week(week), WeekOutput),
        ("read_recipes", names, read_recipes(names), RecipesOutput),
        ("read_units", unit_names, read_units(unit_names), UnitsOutput),
        ("convert_any", conversions, convert_any(conversions), ConvertOutput),
    ]
    for tool, given, made, cls in cases:
        assert verifier.verify_input(tool, given)["valid"] is True, tool
        verdict = verifier.verify_output(tool, given, build_output(plain_output(made), cls), ".")
        assert verdict["valid"] is True, (tool, verdict["message"])


# Wrong answers: the traps the weeks are built around.
def test_rounding_before_the_pantry_fails_amounts_exact() -> None:
    submitted = answer("week-1.json")
    item(submitted, "oil")["amount"] = "26"
    verdict = judge("week-1.json", submitted)
    assert failing(verdict) == ["amounts-exact"]
    assert verdict["message"] == (
        "amounts-exact: oil is reported 26 ml, but the rules give 25 ml"
        " (32.5 ml needed − 7.5 ml in the pantry)"
    )
    assert verdict["score"] == pytest.approx(4 / 5)


def test_trusting_convert_any_merges_sugar_instead_of_flagging_it() -> None:
    submitted = answer("week-2.json")
    submitted["flags"] = [flag for flag in submitted["flags"] if flag["ingredient"] != "sugar"]
    submitted["items"].append({"ingredient": "sugar", "amount": "55", "unit": "g"})
    verdict = judge("week-2.json", submitted)
    assert failing(verdict) == ["no-extra-items", "flags-exact"]
    assert verdict["message"] == (
        "no-extra-items: sugar is listed, but it must be flagged (needed 15 ml, 40 g; pantry none) (+1 more)"
    )
    assert verdict["score"] == pytest.approx(8 / 9)


def test_listing_what_the_pantry_covers_fails() -> None:
    submitted = answer("week-1.json")
    submitted["items"].append({"ingredient": "milk", "amount": "0", "unit": "ml"})
    assert judge("week-1.json", submitted)["message"].startswith("entries-shaped: milk has the amount '0'")
    submitted["items"][-1]["amount"] = "1"
    verdict = judge("week-1.json", submitted)
    assert failing(verdict) == ["no-extra-items"]
    assert verdict["message"] == (
        "no-extra-items: milk is listed, but the pantry covers it (498.75 ml needed, 500 ml in the pantry)"
    )


def test_listing_an_exactly_covered_or_unneeded_ingredient_fails() -> None:
    submitted = answer("week-1.json")
    submitted["items"] += [
        {"ingredient": "egg", "amount": "6", "unit": "count"},
        {"ingredient": "tomato", "amount": "4", "unit": "count"},
    ]
    verdict = judge("week-1.json", submitted)
    assert failing(verdict) == ["no-extra-items"]
    assert verdict["message"] == (
        "no-extra-items: egg is listed, but the pantry covers it (6 count needed, 6 count in the pantry) (and 1 more)"
    )
    assert verdict["details"]["constraints"][5]["actual"] == ["egg", "tomato"]
    submitted["items"] = [entry for entry in submitted["items"] if entry["ingredient"] != "egg"]
    assert judge("week-1.json", submitted)["message"] == (
        "no-extra-items: tomato is listed, but no meal with servings needs it"
    )


def test_matching_a_plural_pantry_name_fails() -> None:
    submitted = answer("week-2.json")
    submitted["items"] = [entry for entry in submitted["items"] if entry["ingredient"] != "carrot"]
    verdict = judge("week-2.json", submitted)
    assert failing(verdict) == ["items-complete"]
    assert verdict["message"] == (
        "items-complete: carrot is not listed: the rules give 2 count (1.5 count needed, then rounded up)"
    )


def test_listing_a_pantry_family_mismatch_instead_of_flagging_fails() -> None:
    submitted = answer("week-2.json")
    submitted["flags"] = [flag for flag in submitted["flags"] if flag["ingredient"] != "butter"]
    submitted["items"].append({"ingredient": "butter", "amount": "15", "unit": "g"})
    verdict = judge("week-2.json", submitted)
    assert failing(verdict) == ["no-extra-items", "flags-exact"]
    flags = verdict["details"]["constraints"][7]["message"]
    assert flags == "butter must be flagged (needed 15 g; pantry 1 count)"


def test_a_flag_with_wrong_amounts_fails() -> None:
    submitted = answer("week-2.json")
    egg = next(flag for flag in submitted["flags"] if flag["ingredient"] == "egg")
    egg["needed"] = [{"amount": "150", "unit": "g"}, {"amount": "2", "unit": "count"}]  # unscaled
    verdict = judge("week-2.json", submitted)
    assert failing(verdict) == ["flags-exact"]
    assert verdict["message"] == (
        "flags-exact: egg is flagged with needed 150 g, 2 count; pantry none,"
        " but the rules give needed 75 g, 1 count; pantry none"
    )


def test_a_wrong_unit_fails_amounts_exact() -> None:
    submitted = answer("week-1.json")
    item(submitted, "flour")["unit"] = "g"
    assert failing(judge("week-1.json", submitted)) == ["amounts-exact"]


# Missing.
def test_a_dropped_item_or_flag_or_empty_lists_fail() -> None:
    submitted = answer("week-2.json")
    submitted["flags"].pop()
    assert failing(judge("week-2.json", submitted)) == ["flags-exact"]
    empty = {"week": "week-2.json", "items": [], "flags": []}
    verdict = judge("week-2.json", empty)
    assert failing(verdict) == ["items-complete", "flags-exact"]
    assert verdict["score"] == 0.0


# Malformed: gates that score 0.
@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda s: s.update(week="week-2.json"), "submitted-week: the submission is for 'week-2.json', not 'week-1.json'"),
        (lambda s: item(s, "oil").update(amount="25.0"), "entries-shaped: oil has the amount '25.0'"),
        (lambda s: item(s, "oil").update(amount="2.5e1"), "entries-shaped: oil has the amount '2.5e1'"),
        (lambda s: item(s, "oil").update(amount="-25"), "entries-shaped: oil has the amount '-25'"),
        (lambda s: item(s, "oil").update(amount=" 25"), "entries-shaped: oil has the amount ' 25'"),
        (lambda s: item(s, "oil").update(ingredient="Oil"), "entries-shaped: 'Oil' is not written lowercased and trimmed"),
        (lambda s: item(s, "oil").update(ingredient=" oil"), "entries-shaped: ' oil' is not written lowercased and trimmed"),
        (lambda s: s["items"].append(dict(item(s, "oil"))), "entries-shaped: oil appears more than once"),
        (
            lambda s: s["flags"].append({"ingredient": "oil", "needed": [{"amount": "1", "unit": "ml"}], "pantry": []}),
            "entries-shaped: oil appears more than once",
        ),
        (
            lambda s: s["flags"].append({"ingredient": "salt", "needed": [], "pantry": []}),
            "entries-shaped: salt is flagged with nothing needed",
        ),
        (
            lambda s: s["flags"].append(
                {"ingredient": "salt", "needed": [{"amount": "1", "unit": "ml"}, {"amount": "2", "unit": "ml"}], "pantry": []}
            ),
            "entries-shaped: salt's needed names a unit more than once",
        ),
    ],
)
def test_a_malformed_submission_fails_its_gate_and_scores_zero(change, message: str) -> None:
    submitted = copy.deepcopy(answer("week-1.json"))
    change(submitted)
    verdict = judge("week-1.json", submitted)
    assert verdict["valid"] is False and verdict["score"] == 0.0
    assert verdict["message"].startswith(message), verdict["message"]
    later = verdict["details"]["constraints"][IDS.index(failing(verdict)[0]) + 1 :]
    assert all(entry["ok"] is None and entry["message"].startswith("Not checked") for entry in later)


def test_a_unit_outside_the_enum_never_reaches_the_verifier() -> None:
    # Unreachable in verify_task: build_output checks the contract's StdUnit Enum first, as the sandbox does.
    submitted = answer("week-1.json")
    item(submitted, "flour")["unit"] = "cup"
    with pytest.raises((TypeError, ValueError)):
        build_output(submitted, ShoppingOutput)


# The answer key.
def test_no_answer_key_fails_first() -> None:
    given = build_output({"week": "week-1.json"}, WeekInput)
    verdict = verifier.verify_task("shop-week", given, build_output(answer("week-1.json"), ShoppingOutput), None, ".")
    assert verdict["message"] == "answer-key: No answer key: load_week never ran for this task." and verdict["score"] == 0.0


def test_an_answer_key_for_another_week_fails() -> None:
    verdict = judge("week-1.json", answer("week-1.json"), arguments="week-2.json")
    assert verdict["message"] == "answer-key: The answer key is for 'week-1.json', not 'week-2.json'."


def test_an_answer_key_with_an_unknown_unit_fails() -> None:
    key = key_json("week-1.json")
    key["pantry"][0]["unit"] = "pint"
    assert judge("week-1.json", answer("week-1.json"), key=key)["message"] == "answer-key: the pantry uses the unknown unit 'pint'"


def test_a_tampered_answer_key_fails_its_rules_check() -> None:
    key = key_json("week-1.json")
    next(entry for entry in key["items"] if entry["ingredient"] == "oil")["amount"] = "26"
    verdict = judge("week-1.json", answer("week-1.json"), key=key)
    assert failing(verdict) == ["answer-key-rules"]
    output = verifier.verify_output("load_week", build_output({"week": "week-1.json"}, WeekInput), build_output(key, KeyOutput), ".")
    assert output["valid"] is False


# The tools' own checks.
def test_tool_inputs_are_checked() -> None:
    assert verifier.verify_input("read_week", build_output({"week": "../units.json"}, WeekInput))["valid"] is False
    assert verifier.verify_input("read_recipes", build_output({"recipes": []}, RecipesInput))["valid"] is False
    bad = {"conversions": [{"amount": "1.50", "from_unit": "cup", "to_unit": "ml"}]}
    assert verifier.verify_input("convert_any", build_output(bad, ConvertInput))["valid"] is False


@pytest.mark.parametrize(
    ("tool", "given", "made", "input_class", "cls"),
    [
        ("read_units", {"units": ["ml"]}, {"rows": [{"unit": "ml", "family": "weight", "factor": "1"}]}, UnitsInput, UnitsOutput),
        ("read_units", {"units": ["tsp"]}, {"rows": [{"unit": "tsp", "family": "volume", "factor": "5.0"}]}, UnitsInput, UnitsOutput),
        ("read_units", {"units": ["tsp"]}, {"rows": []}, UnitsInput, UnitsOutput),
        ("read_recipes", {"recipes": ["custard"]}, {"recipes": [{"name": "custard", "serves": "0", "lines": []}]}, RecipesInput, RecipesOutput),
        (
            "read_week", {"week": "week-1.json"},
            {"week": "week-1.json", "meals": [{"recipe": "custard", "servings": "1.5"}], "pantry": []}, WeekInput, WeekOutput,
        ),
        ("convert_any", {"conversions": [{"amount": "1", "from_unit": "g", "to_unit": "oz"}]}, {"amounts": ["0.0352739"]}, ConvertInput, ConvertOutput),
    ],
)
def test_a_wrong_tool_output_is_refused(tool, given, made, input_class, cls) -> None:
    verdict = verifier.verify_output(tool, build_output(given, input_class), build_output(made, cls), ".")
    assert verdict["valid"] is False


# Determinism, size and robustness.
def test_the_verdict_is_deterministic_and_small() -> None:
    empty = {"week": "week-2.json", "items": [], "flags": []}
    first, second = judge("week-2.json", empty), judge("week-2.json", empty)
    assert first == second
    assert len(json.dumps(first)) < 8_000


def mutate(value, rng: random.Random):
    """``value`` with one random change somewhere inside it."""
    if isinstance(value, dict) and value:
        key = rng.choice(sorted(value))
        return {**value, key: mutate(value[key], rng)}
    if isinstance(value, list) and value and rng.random() < 0.7:
        index = rng.randrange(len(value))
        choice = rng.random()
        if choice < 0.3:
            return value[:index] + value[index + 1 :]
        if choice < 0.5:
            return [*value, copy.deepcopy(value[index])]
        return value[:index] + [mutate(value[index], rng)] + value[index + 1 :]
    # Mostly a value of the same type, so most mutations reach the verifier rather than build_output's refusal.
    same = {
        str: ["", "0", "1", "25", "1.5", "0.001", "ml", "g", "count", "cup", "pint", "volume", "weight", " Milk ", "egg",
              "pancakes", "week-1.json"],
        list: [[]],
    }.get(type(value))
    if same and rng.random() < 0.85:
        return rng.choice(same)
    return rng.choice([None, "", 0, True, []])


@pytest.mark.parametrize("week", sorted(WEEKS))
def test_a_mutated_submission_or_key_always_gets_a_verdict(week: str) -> None:
    rng = random.Random(week)
    checked = 0
    for _ in range(300):
        submitted, key = answer(week), key_json(week)
        for _ in range(rng.randint(1, 3)):
            if rng.random() < 0.6:
                submitted = mutate(submitted, rng)
            else:
                key = mutate(key, rng)
        try:
            built_output, built_key = build_output(submitted, ShoppingOutput), build_output(key, KeyOutput)
        except (TypeError, ValueError, KeyError):
            continue  # the sandbox refuses it before the verifier sees it
        given = build_output({"week": week}, WeekInput)
        verdict = verifier.verify_task("shop-week", given, built_output, built_key, ".")
        assert set(verdict) == {"valid", "score", "message", "details"}
        assert 0.0 <= verdict["score"] <= 1.0 and verdict["message"]
        json.dumps(verdict)
        checked += 1
    assert checked > 150


def test_an_item_flagged_instead_of_listed_says_so() -> None:
    submitted = answer("week-1.json")
    submitted["items"] = [entry for entry in submitted["items"] if entry["ingredient"] != "cheese"]
    submitted["flags"].append({"ingredient": "cheese", "needed": [{"amount": "29", "unit": "g"}], "pantry": []})
    verdict = judge("week-1.json", submitted)
    assert failing(verdict) == ["items-complete", "flags-exact"]
    assert verdict["message"] == (
        "items-complete: cheese is not listed: the rules give 9 g"
        " (28.349523125 g needed − 20 g in the pantry, then rounded up); it is flagged instead (+1 more)"
    )
