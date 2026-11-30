"""Both implementations of the rules (the plugin's and the verifier's) against the hand-derived answers."""

from __future__ import annotations

from fractions import Fraction

import pytest
from expected import WEEKS, entries

from contract import WeekInput
from plugin.grocery import load, load_week, recipes, units
from plugin.rules import ceiling, shopping
from verifier import rules as verifier_rules


@pytest.mark.parametrize("week", sorted(WEEKS))
def test_the_plugin_builds_each_list_as_derived_by_hand(week: str) -> None:
    data = load(week)
    items, flags = shopping(data.meals, data.pantry, recipes(), units())
    assert entries(items, flags) == WEEKS[week]


@pytest.mark.parametrize("week", sorted(WEEKS))
def test_the_verifier_builds_each_list_as_derived_by_hand(week: str) -> None:
    outcomes = verifier_rules.judge(load_week(WeekInput(week=week)))
    items = {n: (str(o["amount"]), o["unit"].value) for n, o in outcomes.items() if o["kind"] == "item"}
    flags = {
        n: ({u.value: str(a) for u, a in o["needed"].items()}, {u.value: str(a) for u, a in o["pantry"].items()})
        for n, o in outcomes.items()
        if o["kind"] == "flag"
    }
    assert (items, flags) == WEEKS[week]


def test_the_verifier_sees_why_each_item_is_off_the_list() -> None:
    week1 = verifier_rules.judge(load_week(WeekInput(week="week-1.json")))
    assert week1["milk"]["kind"] == "covered" and week1["milk"]["need"] == Fraction("498.75")
    assert week1["egg"]["kind"] == "covered" and week1["egg"]["need"] == week1["egg"]["have"] == 6
    assert "tomato" not in week1 and "rice" not in week1  # 0 servings; no meal needs it
    assert week1["oil"]["need"] == Fraction("32.5") and week1["oil"]["have"] == Fraction("7.5")
    week2 = verifier_rules.judge(load_week(WeekInput(week="week-2.json")))
    assert week2["milk"]["have"] == 250  # " Milk " matches milk
    assert week2["carrot"]["have"] == 0  # "carrots" does not


@pytest.mark.parametrize(
    ("value", "up"),
    [(Fraction(0), 0), (Fraction(25), 25), (Fraction(3, 2), 2), (Fraction(2, 3), 1), (Fraction("8.349523125"), 9),
     (Fraction(1, 10**12), 1), (Fraction(-1, 2), 0)],
)
def test_rounding_up_is_an_exact_ceiling(value: Fraction, up: int) -> None:
    assert ceiling(value) == up


@pytest.mark.parametrize(
    ("value", "text"),
    [(Fraction("32.5"), "32.5"), (Fraction("8.349523125"), "8.349523125"), (Fraction(25), "25"), (Fraction(2, 3), "≈0.666667")],
)
def test_amounts_are_shown_exactly_when_they_end(value: Fraction, text: str) -> None:
    assert verifier_rules.shown(value) == text
