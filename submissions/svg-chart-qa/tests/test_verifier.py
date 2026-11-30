from __future__ import annotations

import math
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import AnswerKeyOutput, AnswerOutput, ChartInput, DrawOutput
from plugin.chart import answer_key, draw_chart

TASK = "answer-chart-question"


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def _given(seed: int, kind: str) -> ChartInput:
    return build_output({"seed": seed, "question": kind}, ChartInput)


def _key(given: ChartInput, tmp_path: Path) -> AnswerKeyOutput:
    return build_output(plain_output(answer_key(given, tmp_path)), AnswerKeyOutput)


def _check(kind: str, answer: dict, *, seed: int = 11, tmp_path: Path) -> dict:
    given = _given(seed, kind)
    output = build_output(answer, AnswerOutput)
    return verifier.verify_task(TASK, given, output, _key(given, tmp_path), str(tmp_path))


def test_approves_the_tools_and_a_right_answer_of_every_kind(tmp_path: Path) -> None:
    for kind in ("value_of", "largest", "smallest", "difference", "count_above"):
        given = _given(11, kind)
        drawn = build_output(plain_output(draw_chart(given, tmp_path)), DrawOutput)
        key = _key(given, tmp_path)
        assert verifier.verify_input("draw_chart", given)["valid"] is True
        assert verifier.verify_output("draw_chart", given, drawn, str(tmp_path))["valid"] is True
        assert verifier.verify_output("answer_key", given, key, str(tmp_path))["valid"] is True
        answer = {"category": key.category, "number": key.number}
        verdict = _check(kind, answer, tmp_path=tmp_path)
        assert verdict["valid"] is True and verdict["score"] == 1.0, verdict


def test_refuses_a_wrong_category_and_names_the_right_one(tmp_path: Path) -> None:
    key = _key(_given(11, "largest"), tmp_path)
    wrong = next(category for category in key.categories if category != key.category)
    verdict = _check("largest", {"category": wrong, "number": None}, tmp_path=tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.0 and verdict["details"]["expected"] == key.category


def test_accepts_a_category_in_other_case_or_spacing_but_not_one_off_the_chart(tmp_path: Path) -> None:
    key = _key(_given(11, "smallest"), tmp_path)
    assert _check("smallest", {"category": f"  {key.category.upper()} ", "number": None}, tmp_path=tmp_path)["valid"]
    verdict = _check("smallest", {"category": "Durian", "number": None}, tmp_path=tmp_path)
    assert verdict["valid"] is False and "not a category on the chart" in verdict["message"]


@pytest.mark.parametrize(
    ("kind", "answer"),
    [
        ("largest", {"category": None, "number": None}),  # missing
        ("largest", {"category": None, "number": 3.0}),  # a number for a category question
        ("largest", {"category": "Apples", "number": 3.0}),  # both
        ("value_of", {"category": "Apples", "number": None}),  # a category for a number question
        ("value_of", {"category": None, "number": None}),  # missing
    ],
)
def test_refuses_a_missing_or_malformed_answer(kind: str, answer: dict, tmp_path: Path) -> None:
    verdict = _check(kind, answer, tmp_path=tmp_path)
    assert verdict["valid"] is False and "alone" in verdict["message"]


@pytest.mark.parametrize("number", [math.nan, math.inf, -math.inf])
def test_refuses_a_number_that_is_not_finite(number: float, tmp_path: Path) -> None:
    assert _check("value_of", {"category": None, "number": number}, tmp_path=tmp_path)["valid"] is False


def test_numbers_pass_up_to_the_tolerance_and_fail_past_it(tmp_path: Path) -> None:
    key = _key(_given(11, "value_of"), tmp_path)
    tolerance = max(0.05 * key.number, 0.5)
    for number, valid in [
        (key.number, True),
        (key.number + tolerance, True),
        (key.number - tolerance, True),
        (key.number + tolerance + 0.01, False),
        (key.number - tolerance - 0.01, False),
    ]:
        assert _check("value_of", {"category": None, "number": number}, tmp_path=tmp_path)["valid"] is valid, number


def test_small_differences_keep_half_a_unit_of_tolerance(tmp_path: Path) -> None:
    for seed in range(500):
        key = _key(_given(seed, "difference"), tmp_path)
        if key.number * 0.05 < 0.5:
            break
    else:
        pytest.fail("no difference small enough to need the least tolerance")
    assert _check("difference", {"category": None, "number": key.number + 0.5}, seed=seed, tmp_path=tmp_path)["valid"]
    assert not _check("difference", {"category": None, "number": key.number + 0.6}, seed=seed, tmp_path=tmp_path)["valid"]


def test_counts_must_be_exact_and_whole(tmp_path: Path) -> None:
    key = _key(_given(11, "count_above"), tmp_path)
    assert _check("count_above", {"category": None, "number": key.number}, tmp_path=tmp_path)["valid"] is True
    assert _check("count_above", {"category": None, "number": key.number + 1}, tmp_path=tmp_path)["valid"] is False
    verdict = _check("count_above", {"category": None, "number": key.number + 0.4}, tmp_path=tmp_path)
    assert verdict["valid"] is False and "whole" in verdict["message"]


def test_a_count_of_zero_is_checked_like_any_other(tmp_path: Path) -> None:
    for seed in range(500):
        key = _key(_given(seed, "count_above"), tmp_path)
        if key.number == 0:
            break
    else:
        pytest.fail("no chart with every bar below its threshold")
    assert _check("count_above", {"category": None, "number": 0}, seed=seed, tmp_path=tmp_path)["valid"] is True
    assert _check("count_above", {"category": None, "number": 1}, seed=seed, tmp_path=tmp_path)["valid"] is False


def test_refuses_a_seed_out_of_range() -> None:
    verdict = verifier.verify_input("draw_chart", _given(1_000_000, "largest"))
    assert verdict["valid"] is False and "seed" in verdict["message"]
    assert verifier.verify_input("answer_key", _given(-1, "largest"))["valid"] is False


def test_refuses_a_chart_that_differs_from_the_saved_file_or_leaks_values(tmp_path: Path) -> None:
    given = _given(11, "value_of")
    drawn = plain_output(draw_chart(given, tmp_path))
    (tmp_path / "chart.svg").write_text("<svg></svg>\n")
    assert verifier.verify_output("draw_chart", given, build_output(drawn, DrawOutput), str(tmp_path))["valid"] is False
    leaky = drawn["svg"].replace('<rect class="bar"', '<rect class="bar" data-value="1"', 1)
    (tmp_path / "chart.svg").write_text(leaky)
    verdict = verifier.verify_output("draw_chart", given, build_output({**drawn, "svg": leaky}, DrawOutput), str(tmp_path))
    assert verdict["valid"] is False and verdict["details"]["leaks"] == ["data-"]
    (tmp_path / "chart.svg").unlink()
    assert verifier.verify_output("draw_chart", given, build_output(drawn, DrawOutput), str(tmp_path))["valid"] is False


def test_refuses_a_key_that_does_not_follow_from_its_chart(tmp_path: Path) -> None:
    given = _given(11, "largest")
    key = plain_output(answer_key(given, tmp_path))
    wrong = next(category for category in key["categories"] if category != key["category"])
    for broken in [
        {**key, "category": wrong},  # the wrong answer
        {**key, "kind": "smallest"},  # another question's key
        {**key, "values": key["values"][:-1]},  # a value missing
        {**key, "categories": [key["categories"][0]] * len(key["categories"])},  # duplicate labels
    ]:
        built = build_output(broken, AnswerKeyOutput)
        assert verifier.verify_output("answer_key", given, built, str(tmp_path))["valid"] is False
        output = build_output({"category": key["category"], "number": None}, AnswerOutput)
        assert verifier.verify_task(TASK, given, output, built, str(tmp_path))["valid"] is False
    output = build_output({"category": key["category"], "number": None}, AnswerOutput)
    assert verifier.verify_task(TASK, given, output, None, str(tmp_path))["valid"] is False
