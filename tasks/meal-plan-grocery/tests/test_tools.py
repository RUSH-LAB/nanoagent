from __future__ import annotations

from fractions import Fraction

import pytest

from contract import Conversion, ConvertInput, Family, RecipesInput, UnitsInput, WeekInput
from plugin import grocery
from plugin.grocery import convert_any, load_week, read_recipes, read_units, read_week


def test_read_week_gives_the_week_as_written() -> None:
    week = read_week(WeekInput(week="week-2.json"))
    assert [(m.recipe, m.servings) for m in week.meals] == [("custard", "2"), ("pancakes", "2"), ("lentil stew", "1")]
    assert week.pantry[0].ingredient == " Milk "


def test_the_answer_key_and_the_agent_tools_agree() -> None:
    key = load_week(WeekInput(week="week-1.json"))
    assert (key.meals, key.pantry) == (read_week(WeekInput(week="week-1.json")).meals, read_week(WeekInput(week="week-1.json")).pantry)
    assert key.recipes == read_recipes(RecipesInput(recipes=["pancakes", "omelette", "tomato soup"])).recipes
    assert key.units == read_units(UnitsInput(units=[row.unit for row in key.units])).rows


def test_read_units_gives_exact_factors() -> None:
    rows = read_units(UnitsInput(units=["tsp", "oz", "count"])).rows
    assert [(r.family, r.factor) for r in rows] == [(Family.VOLUME, "5"), (Family.WEIGHT, "28.349523125"), (Family.COUNT, "1")]


def test_convert_any_crosses_families_as_water_and_rounds() -> None:
    conversions = [
        Conversion(amount="2", from_unit="tbsp", to_unit="tsp"),
        Conversion(amount="15", from_unit="ml", to_unit="g"),  # the trap: volume to weight
        Conversion(amount="1", from_unit="g", to_unit="oz"),
    ]
    assert convert_any(ConvertInput(conversions=conversions)).amounts == ["6", "15", "0.035274"]
    with pytest.raises(ValueError, match="count converts only to count"):
        convert_any(ConvertInput(conversions=[Conversion(amount="1", from_unit="count", to_unit="g")]))


@pytest.mark.parametrize(
    ("call", "error"),
    [
        (lambda: read_week(WeekInput(week="../units.json")), ValueError),
        (lambda: read_week(WeekInput(week="week-9.json")), FileNotFoundError),
        (lambda: read_recipes(RecipesInput(recipes=["pizza"])), ValueError),
        (lambda: read_units(UnitsInput(units=["pinch"])), ValueError),
    ],
)
def test_unknown_names_raise(call, error: type[Exception]) -> None:
    with pytest.raises(error):
        call()


@pytest.mark.parametrize(
    ("week", "match"),
    [
        ('{"meals": [{"recipe": "pizza", "servings": "1"}], "pantry": []}', "unknown recipe"),
        ('{"meals": [{"recipe": "custard", "servings": "1.5"}], "pantry": []}', "whole number"),
        ('{"meals": [], "pantry": [{"ingredient": "milk", "amount": "1", "unit": "pint"}]}', "unknown unit"),
        ('{"meals": [], "pantry": [{"ingredient": "milk", "amount": "1.50", "unit": "l"}]}', "canonical"),
        ('{"meals": [], "pantry": [{"ingredient": "milk", "amount": "0", "unit": "l"}]}', "positive"),
    ],
)
def test_a_bad_week_file_raises(tmp_path, monkeypatch, week: str, match: str) -> None:
    (tmp_path / "weeks").mkdir()
    (tmp_path / "weeks" / "bad.json").write_text(week)
    for name in ("units.json", "recipes.json"):
        (tmp_path / name).write_text((grocery.DATA / name).read_text())
    monkeypatch.setattr(grocery, "DATA", tmp_path)
    with pytest.raises(ValueError, match=match):
        read_week(WeekInput(week="bad.json"))


@pytest.mark.parametrize(
    ("value", "shown"),
    [("0.0000005", "0.000001"), ("0.00000049", "0"), ("10", "10"), ("2.5", "2.5"), ("1000000.1234565", "1000000.123457")],
)
def test_convert_any_rounds_half_up_to_6_places_in_integers(value: str, shown: str) -> None:
    assert grocery.text(Fraction(value)) == shown
