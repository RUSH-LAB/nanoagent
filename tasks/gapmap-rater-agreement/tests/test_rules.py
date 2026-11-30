"""The rules one at a time: selected raters only (G1), complete gaps (G2), the vote sums (G3), the reduced
integer kappa and its null case (G4), majorities and unanimity (G5) and gap order (G6), plus the checks on a
table and a selection, and integer arithmetic throughout."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from plugin.rules import agreement, gap_result, kappa, ratings_problem, selection_problem, selection_shape_problem

RULES = Path(__file__).resolve().parents[1] / "src" / "plugin" / "rules.py"
LABELS = ["yes", "maybe", "no"]


def gap(gap_id: str, **ratings: str) -> dict:
    return {"gap_id": gap_id, "pair": ["a", "b"], "ratings": ratings}


def test_g1_counts_only_the_selected_raters() -> None:
    found = agreement(LABELS, [gap("G1", A="yes", B="yes", C="no")], ["A", "B"])
    assert found["label_totals"] == [{"label": "yes", "votes": 2}, {"label": "maybe", "votes": 0}, {"label": "no", "votes": 0}]
    assert found["gaps"][0] == {"gap_id": "G1", "majority": "yes", "unanimous": True}


def test_g2_keeps_only_complete_gaps_for_kappa() -> None:
    gaps = [gap("G1", A="yes", B="yes"), gap("G2", A="no"), gap("G3", A="no", B="no")]
    assert kappa(LABELS, gaps, ["A", "B"])[:2] == (2, [2, 0, 2])


def test_g3_and_g4_give_the_textbook_kappa_reduced() -> None:
    # Two raters on 4 gaps: yes/yes, yes/no, no/no, no/no. M = 8, S = 4 + 2 + 4 + 4 = 14, totals [3, 0, 5],
    # T = 34; kappa = (8 * 6 - 34) / (64 - 34) = 14/30 = 7/15.
    gaps = [gap("G1", A="yes", B="yes"), gap("G2", A="yes", B="no"), gap("G3", A="no", B="no"), gap("G4", A="no", B="no")]
    assert kappa(LABELS, gaps, ["A", "B"]) == (4, [3, 0, 5], {"numerator": 7, "denominator": 15})


def test_g4_puts_the_sign_on_the_numerator() -> None:
    gaps = [gap("G1", A="yes", B="no"), gap("G2", A="no", B="yes")]
    assert kappa(LABELS, gaps, ["A", "B"])[2] == {"numerator": -1, "denominator": 1}


def test_g4_is_1_on_perfect_agreement_with_two_labels() -> None:
    gaps = [gap("G1", A="yes", B="yes", C="yes"), gap("G2", A="no", B="no", C="no")]
    assert kappa(LABELS, gaps, ["A", "B", "C"])[2] == {"numerator": 1, "denominator": 1}


@pytest.mark.parametrize(
    "gaps",
    [[gap("G1", A="yes", B="yes"), gap("G2", A="yes", B="yes")], [gap("G1", A="yes")], []],
    ids=["one-label", "no-complete-gap", "no-gap"],
)
def test_g4_is_null_when_m_squared_equals_t(gaps: list) -> None:
    assert kappa(LABELS, gaps, ["A", "B"])[2] is None


@pytest.mark.parametrize(
    ("ratings", "selected", "majority", "unanimous"),
    [
        ({"A": "yes", "B": "yes", "C": "no"}, ["A", "B", "C"], "yes", False),
        ({"A": "yes", "B": "maybe", "C": "no"}, ["A", "B", "C"], None, False),
        ({"A": "yes", "B": "no"}, ["A", "B", "C"], None, False),
        ({"A": "no", "B": "no"}, ["A", "B", "C"], "no", False),
        ({"C": "no"}, ["A", "B"], None, False),
        ({"A": "maybe", "B": "maybe"}, ["A", "B"], "maybe", True),
        ({"A": "no", "B": "no", "C": "yes"}, ["A", "B"], "no", True),
    ],
    ids=["two-to-one", "three-way-tie", "two-way-tie-one-missing", "incomplete-agree", "no-selected-rating", "unanimous", "unselected-dissent"],
)
def test_g5_gives_a_strict_majority_and_unanimity(ratings: dict, selected: list, majority, unanimous: bool) -> None:
    assert gap_result(gap("G1", **ratings), LABELS, selected) == {"gap_id": "G1", "majority": majority, "unanimous": unanimous}


def test_g6_lists_gaps_by_gap_id() -> None:
    found = agreement(LABELS, [gap("G2", A="no"), gap("G10", A="no"), gap("G1", A="no")], ["A", "B"])
    assert [entry["gap_id"] for entry in found["gaps"]] == ["G1", "G10", "G2"]


@pytest.mark.parametrize(
    ("labels", "raters", "gaps", "words"),
    [
        ([], ["A"], [], "needs at least 2 labels, not 0"),
        (["yes"], ["A"], [], "needs at least 2 labels, not 1"),
        (["yes", "yes"], ["A"], [], "label 'yes' is listed more than once"),
        (["yes", ""], ["A"], [], "label '' is not a non-empty string"),
        (LABELS, ["B", "A"], [], "raters are not sorted ascending: 'B' comes before 'A'"),
        (LABELS, ["A", "A"], [], "rater 'A' is listed more than once"),
        (LABELS, ["A"], [gap("G1", Z="yes")], "gap G1 is rated by 'Z', who is not a rater of the table"),
        (LABELS, ["A"], [gap("G1", A="perhaps")], "gap G1's rating by A is 'perhaps', which is not a label of the table"),
        (LABELS, ["A"], [gap("G2"), gap("G1")], "gap ids are not sorted ascending: 'G2' comes before 'G1'"),
        (LABELS, ["A"], [gap("G1"), gap("G1")], "gap id 'G1' is listed more than once"),
        (LABELS, ["A"], [{"gap_id": "G1", "pair": ["a"], "ratings": {}}], "pair must be two non-empty strings"),
    ],
)
def test_ratings_problem_names_what_is_wrong(labels: list, raters: list, gaps: list, words: str) -> None:
    assert words in ratings_problem(labels, raters, gaps)


def test_ratings_problem_keeps_the_labels_in_their_own_order() -> None:
    assert ratings_problem(["novel", "partly_novel", "not_novel"], ["A", "B"], [gap("G1", A="novel")]) is None


@pytest.mark.parametrize(
    ("selected", "words"),
    [
        (["A"], "at least 2 raters, not 1"),
        ([], "at least 2 raters, not 0"),
        (["B", "A"], "not sorted ascending: 'B' comes before 'A'"),
        (["A", "A"], "'A' is listed more than once"),
        (["A", "Z"], "'Z' is not a rater of the table"),
    ],
)
def test_selection_problem_wants_2_or_more_distinct_sorted_known_raters(selected: list, words: str) -> None:
    assert words in selection_problem(["A", "B", "C"], selected)
    assert selection_problem(["A", "B", "C"], ["A", "C"]) is None
    assert selection_shape_problem(["A", "Z"]) is None, "unknown raters need the table"


def test_the_rules_use_integer_arithmetic_only() -> None:
    tree = ast.parse(RULES.read_text(encoding="utf-8"))
    assert not [node for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, float)]
    assert not [node for node in ast.walk(tree) if isinstance(node, ast.BinOp | ast.AugAssign) and isinstance(node.op, ast.Div)]
    assert not [node for node in ast.walk(tree) if isinstance(node, ast.Name) and node.id in ("float", "Fraction")]
    imports = [alias.name for node in ast.walk(tree) if isinstance(node, ast.Import | ast.ImportFrom) for alias in node.names]
    assert imports == ["math"]
