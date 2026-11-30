"""The arithmetic the whole plugin rests on: exact percentages, the cut, the rounding rule, the late
penalty, the drop rule and the cutoffs. The plugin's rules and the verifier's are written apart, so
every check here runs against both."""

from __future__ import annotations

from decimal import Decimal
from fractions import Fraction

import pytest

import verifier.rules as checked
from plugin import rules as made


@pytest.mark.parametrize(
    ("value", "wanted"),
    [
        (Fraction(250, 3), "83.333333"),
        (Fraction(1, 3), "0.333333"),
        (Fraction(100), "100.000000"),
        (Fraction(0), "0.000000"),
        (Fraction("99.9875"), "99.987500"),
        (Fraction(2, 3), "0.666666"),
    ],
)
def test_a_category_value_is_cut_toward_zero_never_rounded(value: Fraction, wanted: str) -> None:
    assert str(made.cut(value)) == wanted
    assert str(checked.cut6(value)) == wanted


@pytest.mark.parametrize(
    ("value", "wanted"),
    [
        ("89.994", "89.99"),
        ("89.995", "90.00"),
        ("89.9949998", "89.99"),
        ("71.245", "71.25"),
        ("71.255", "71.26"),
        ("0", "0.00"),
        ("100", "100.00"),
    ],
)
def test_the_final_percentage_rounds_half_up(value: str, wanted: str) -> None:
    exact = Fraction(Decimal(value))
    assert str(made.round_half_up(exact)) == wanted
    assert str(checked.round2(exact)) == wanted


def test_half_up_differs_from_half_even_where_it_matters() -> None:
    """71.245 is the case: half even gives 71.24, and the rules say 71.25."""
    assert str(made.round_half_up(Fraction(Decimal("71.245")))) == "71.25"
    assert str(Decimal("71.245").quantize(Decimal("0.01"))) == "71.24", "the default is half even"


@pytest.mark.parametrize(
    ("earned", "possible", "days", "wanted"),
    [
        ("10", "10", 0, 100),
        ("10", "10", 1, 90),
        ("10", "10", 3, 70),
        ("10", "10", 5, 70),  # the penalty stops at late_points_max
        ("2", "20", 3, 0),  # 10% less 30 points floors at 0
        (None, "10", 0, 0),  # ungraded earns 0
    ],
)
def test_the_late_penalty_is_in_percentage_points_and_floors_at_zero(earned, possible, days: int, wanted: int) -> None:
    syllabus = made.read_syllabus_data(SYLLABUS)
    item = made.Item("quiz", "q1", None if earned is None else Fraction(Decimal(earned)), Fraction(Decimal(possible)), days)
    assert made.item_percent(item, syllabus) == wanted
    plain, problem = checked.parse_syllabus(SYLLABUS)
    assert problem is None
    other = {"category": "quiz", "name": "q1", "earned": None if earned is None else Fraction(Decimal(earned)), "possible": Fraction(Decimal(possible)), "days_late": days}
    assert checked.item_percent(other, plain) == wanted


SYLLABUS = {
    "course": "Rules",
    "categories": [{"name": "quiz", "weight": "100", "drop_lowest": 1}],
    "late_points_per_day": "10",
    "late_points_max": "30",
    "cutoffs": {"A": "90", "B": "80", "C": "70", "D": "60"},
}


def student(*scores: str):
    items = [{"category": "quiz", "name": f"q{number}", "earned": value, "possible": "10", "days_late": 0} for number, value in enumerate(scores, 1)]
    return {"student": "One", "items": items}


@pytest.mark.parametrize(
    ("scores", "percent", "dropped"),
    [
        (("10", "8", "0"), "90.000000", ["q3"]),
        (("6",), "60.000000", []),  # the last item is never dropped
        (("10", "10"), "100.000000", ["q1"]),  # a tie drops the first by name
        (("3", "3", "1"), "30.000000", ["q3"]),
    ],
)
def test_the_drop_rule(scores: tuple[str, ...], percent: str, dropped: list[str]) -> None:
    plain, _ = checked.parse_syllabus(SYLLABUS)
    students, problem = checked.parse_gradebook({"students": [student(*scores)]}, plain)
    assert problem is None
    found, went, kept = checked.category_percent(students[0], plain["categories"][0], plain)
    assert (str(found), went, kept) == (percent, dropped, len(scores) - len(dropped))


@pytest.mark.parametrize(
    ("percent", "letter"),
    [("90.00", "A"), ("89.99", "B"), ("80.00", "B"), ("70.00", "C"), ("60.00", "D"), ("59.99", "F"), ("0.00", "F"), ("100.00", "A")],
)
def test_a_value_exactly_on_a_cutoff_earns_that_letter(percent: str, letter: str) -> None:
    plain, _ = checked.parse_syllabus(SYLLABUS)
    assert checked.letter_for(Decimal(percent), plain) == letter
    assert made.letter_for(Decimal(percent), made.read_syllabus_data(SYLLABUS)).value == letter


@pytest.mark.parametrize(
    "broken",
    [
        {**SYLLABUS, "categories": [{"name": "quiz", "weight": "90", "drop_lowest": 0}]},
        {**SYLLABUS, "cutoffs": {"A": "80", "B": "90", "C": "70", "D": "60"}},
        {**SYLLABUS, "cutoffs": {"A": "90", "B": "90", "C": "70", "D": "60"}},
        {**SYLLABUS, "cutoffs": {"A": "90", "B": "80", "C": "70"}},
        {**SYLLABUS, "late_points_per_day": "-1"},
        {**SYLLABUS, "categories": [{"name": "quiz", "weight": 100, "drop_lowest": 0}]},
        {**SYLLABUS, "course": ""},
    ],
)
def test_a_syllabus_that_breaks_the_format_is_refused_by_both(broken: dict) -> None:
    found, problem = checked.parse_syllabus(broken)
    assert found is None and problem
    with pytest.raises(made.RuleError):
        made.read_syllabus_data(broken)
