"""The task verdict: gold outputs for every dataset and rater selection against an independent oracle and
hand-worked answers, each typical mistake with its exact score, every malformed shape, the answer key's own
checks, and each tool's call checks."""

from __future__ import annotations

import copy
import itertools

import pytest
from helpers import (
    KAPPA_NEGATIVE,
    KAPPA_NULL,
    KAPPA_ONE,
    QUERIES,
    TASK,
    failed,
    gold,
    kappa,
    pin_for,
    reference_for,
    task_for,
    unchecked,
    verdict,
    with_fields,
)
from oracle import oracle
from slimconfig import build_output, plain_output

import verifier
from contract import AgreementInput, AgreementOutput, Dataset, DatasetInput, PinOutput, RatingsOutput
from plugin import get_ratings, pin_agreement
from plugin.datasets import load

ORDER = ["answer-key", "task-input", "echo", "form", "gaps", "agreement-exact"]
ALL = ["R1", "R2", "R3", "R4"]
EDGE = task_for("edge-cases", ALL)
EDGE_SUBSET = task_for("edge-cases", ["R2", "R4"])


def selections(dataset: str) -> list[list[str]]:
    raters = load(Dataset(dataset))[1]
    return [list(chosen) for size in range(2, len(raters) + 1) for chosen in itertools.combinations(raters, size)]


EVERY_TASK = [(dataset, raters) for dataset in ("small", "standard", "edge-cases") for raters in selections(dataset)]


def totals(novel: int, partly: int, not_novel: int) -> list[dict]:
    return [{"label": "novel", "votes": novel}, {"label": "partly_novel", "votes": partly}, {"label": "not_novel", "votes": not_novel}]


def results(*rows: tuple) -> list[dict]:
    return [{"gap_id": f"G{index:02d}", "majority": majority, "unanimous": unanimous} for index, (majority, unanimous) in enumerate(rows, start=1)]


N, X = "novel", "not_novel"
# The edge-cases table (README, "Edge-case coverage"), worked out by hand. Ratings R1 R2 R3 R4, - missing:
# G01 N N N N, G02 N N N X, G03 N N N N, G04 N N N X, G05 X X - X, G06 N - P X, G07 - - N X, G08 N - N -,
# G09 X X - N, G10 X X - X.
# All raters: complete G01-G04, n = 4, M = 16. Counts (novel, partly, not): (4,0,0) (3,0,1) (4,0,0) (3,0,1),
# S = 16 + 10 + 16 + 10 = 52, totals [14, 0, 2], T = 196 + 4 = 200.
# kappa = (16 * 36 - 3 * 200) / (3 * (256 - 200)) = -24/168 = -1/7.
EDGE_ALL = {
    "dataset": "edge-cases",
    "raters": ALL,
    "complete_gaps": 4,
    "label_totals": totals(14, 0, 2),
    "kappa": kappa(-1, 7),
    "gaps": results((N, True), (N, False), (N, True), (N, False), (X, False), (None, False), (None, False), (N, False), (X, False), (X, False)),
}
# R2 and R4: complete G01-G05, G09, G10, n = 2, M = 14. Counts: (2,0,0) (1,0,1) (2,0,0) (1,0,1) (0,0,2)
# (1,0,1) (0,0,2), S = 4 + 2 + 4 + 2 + 4 + 2 + 4 = 22, totals [7, 0, 7], T = 98.
# kappa = (14 * 8 - 98) / (196 - 98) = 14/98 = 1/7. G08 has no rating from either: majority null.
EDGE_PAIR = {
    "dataset": "edge-cases",
    "raters": ["R2", "R4"],
    "complete_gaps": 7,
    "label_totals": totals(7, 0, 7),
    "kappa": kappa(1, 7),
    "gaps": results((N, True), (None, False), (N, True), (None, False), (X, True), (X, False), (X, False), (None, False), (None, False), (X, True)),
}


@pytest.mark.parametrize(("dataset", "raters"), EVERY_TASK)
def test_the_answer_key_agrees_with_the_oracle(dataset: str, raters: list) -> None:
    labels, _, gaps = load(Dataset(dataset))
    assert gold(task_for(dataset, raters)) == {"dataset": dataset, "raters": raters, **oracle(labels, gaps, raters)}


def test_every_selection_is_checked() -> None:
    assert len(EVERY_TASK) == 4 + 11 + 11


@pytest.mark.parametrize(("task", "expected"), [(EDGE, EDGE_ALL), (EDGE_SUBSET, EDGE_PAIR)], ids=["all-raters", "R2-R4"])
def test_the_edge_cases_queries_match_the_hand_worked_answers(task: dict, expected: dict) -> None:
    assert gold(task) == expected


@pytest.mark.parametrize(
    ("raters", "value"),
    [(KAPPA_NULL, None), (KAPPA_ONE, kappa(1, 1)), (KAPPA_NEGATIVE, kappa(-3, 13))],
    ids=["null", "one", "negative"],
)
def test_the_test_only_selections_reach_null_1_and_negative_kappa(raters: list, value) -> None:
    found = gold(task_for("edge-cases", raters))
    assert found["kappa"] == value and found["complete_gaps"] > 0
    used = [total["label"] for total in found["label_totals"] if total["votes"]]
    assert len(used) == 1 if value is None else len(used) >= 2


@pytest.mark.parametrize(("dataset", "raters"), EVERY_TASK)
def test_the_gold_output_is_valid(dataset: str, raters: list) -> None:
    task = task_for(dataset, raters)
    found = verdict(task, gold(task))
    assert found["valid"] is True and found["score"] == 1.0
    assert [entry["id"] for entry in found["details"]["constraints"]] == ORDER
    assert all(entry["ok"] is True for entry in found["details"]["constraints"])
    labels, _, gaps = load(Dataset(dataset))
    assert found["details"]["matched_fields"] == found["details"]["total_fields"] == 2 + len(labels) + 2 * len(gaps)
    assert found["details"]["mismatches"] == []
    assert found["message"].startswith("All 6 checks hold:")


def scored(task: dict, changes: dict) -> dict:
    found = verdict(task, with_fields(gold(task), changes))
    assert failed(found) == ["agreement-exact"] and found["valid"] is False
    return found


# Typical mistakes, each a complete well-formed output with its exact share of the 25 graded fields.
INCOMPLETE_COUNTED = {  # every gap counted: N = 10, M = 40, S = 84, totals [19, 1, 12], T = 506 -> 242/3282
    "complete_gaps": 10, "novel votes": 19, "partly_novel votes": 1, "not_novel votes": 12, "kappa": kappa(121, 1641),
}
FORGOT_N = {"kappa": kappa(17, 23)}  # M = N = 4: (4 * 48 - 3 * 200) / (3 * (16 - 200)) = -408/-552
TIE_BY_ORDER = {"G06 majority": N, "G07 majority": N}  # the first tied label in labels order
TIE_BY_ORDER_PAIR = {"G02 majority": N, "G04 majority": N, "G09 majority": N}
INCOMPLETE_UNANIMOUS = {"G05 unanimous": True, "G08 unanimous": True, "G10 unanimous": True}


@pytest.mark.parametrize(
    ("task", "changes", "matched"),
    [
        (EDGE, INCOMPLETE_COUNTED, 20),
        (EDGE, FORGOT_N, 24),
        (EDGE, TIE_BY_ORDER, 23),
        (EDGE_SUBSET, TIE_BY_ORDER_PAIR, 22),
        (EDGE, INCOMPLETE_UNANIMOUS, 22),
        (task_for("edge-cases", KAPPA_NULL), {"kappa": kappa(0, 1)}, 24),
        (task_for("edge-cases", KAPPA_NULL), {"kappa": kappa(1, 1)}, 24),
    ],
    ids=["incomplete-gaps-counted", "m-without-n", "tie-by-label-order", "tie-by-label-order-pair", "unanimous-incomplete", "null-as-0", "null-as-1"],
)
def test_each_typical_mistake_scores_its_share_of_fields(task: dict, changes: dict, matched: int) -> None:
    found = scored(task, changes)
    assert len(changes) == 25 - matched
    assert found["score"] == matched / 25
    assert (found["details"]["matched_fields"], found["details"]["total_fields"]) == (matched, 25)
    assert {item["field"]: item["submitted"] for item in found["details"]["mismatches"]} == changes


def test_ratings_from_unselected_raters_score_13_of_25() -> None:
    # The all-raters answer submitted for R2 and R4: complete_gaps, novel and not_novel votes, kappa, the
    # majorities of G02, G04, G06, G07, G08 and G09, and unanimous on G05 and G10 are wrong.
    found = verdict(EDGE_SUBSET, {**EDGE_ALL, "raters": ["R2", "R4"]})
    assert failed(found) == ["agreement-exact"] and found["score"] == 13 / 25
    wrong = [item["field"] for item in found["details"]["mismatches"]]
    assert wrong == [
        "complete_gaps", "novel votes", "not_novel votes", "kappa",
        "G02 majority", "G04 majority", "G05 unanimous", "G06 majority", "G07 majority", "G08 majority", "G09 majority", "G10 unanimous",
    ]


def test_an_unreduced_kappa_loses_only_the_kappa_field() -> None:
    # The value is right and only the presentation is wrong, so it is graded, not gated.
    found = scored(EDGE, {"kappa": kappa(-24, 168)})
    assert found["score"] == 24 / 25
    assert found["message"] == "agreement-exact: 1 of 25 fields are wrong: kappa not reduced: -24/168 = -1/7"
    assert found["details"]["mismatches"] == [{"field": "kappa", "expected": kappa(-1, 7), "submitted": kappa(-24, 168)}]
    # An unreduced fraction of another value is an ordinary wrong kappa.
    found = scored(EDGE, {"kappa": kappa(2, 14)})
    assert found["message"].endswith("kappa expected -1/7, submitted 2/14")


def test_the_message_names_wrong_fields_with_expected_and_submitted_values() -> None:
    found = scored(EDGE, {"kappa": kappa(1, 3)})
    assert found["message"] == "agreement-exact: 1 of 25 fields are wrong: kappa expected -1/7, submitted 1/3"
    found = scored(EDGE, {"G06 majority": N})
    assert found["message"].endswith("G06 majority expected null, submitted novel")
    found = scored(task_for("edge-cases", KAPPA_NULL), {"kappa": kappa(0, 1)})
    assert found["message"].endswith("kappa expected null, submitted 0/1")


def test_the_message_names_at_most_5_wrong_fields() -> None:
    found = scored(EDGE, {**INCOMPLETE_COUNTED, **TIE_BY_ORDER})
    assert found["message"].count("expected") == 5 and found["message"].endswith("; and 2 more")
    assert len(found["details"]["mismatches"]) == 7 and found["score"] == 18 / 25


def test_partial_credit_counts_the_fields_of_each_table() -> None:
    # small: complete_gaps, kappa, 2 labels and 6 gaps -> 2 + 2 + 12 = 16 fields.
    found = scored(task_for("small", ["R1", "R2", "R3"]), {"G02 unanimous": True})
    assert found["score"] == 15 / 16
    # standard: 2 + 3 labels + 10 gaps * 2 = 25 fields.
    found = scored(task_for("standard", ALL), {"G01 unanimous": True, "complete_gaps": 9})
    assert found["score"] == 23 / 25


@pytest.mark.parametrize(
    ("change", "words"),
    [
        (lambda output: output["label_totals"].reverse(), "label_totals must list novel, partly_novel, not_novel in that order, not not_novel, partly_novel, novel"),
        (lambda output: output["label_totals"].pop(1), "label_totals must list novel, partly_novel, not_novel in that order, not novel, not_novel"),
        (lambda output: output.update(kappa=kappa(1, 0)), "kappa's denominator must be positive, not 0"),
        (lambda output: output.update(kappa=kappa(1, -7)), "kappa's denominator must be positive, not -7"),
        (lambda output: output["gaps"][5].update(majority="maybe"), "G06 majority 'maybe' is not a label of the table"),
        (lambda output: output["gaps"][5].update(unanimous=True), "G06 is unanimous but has no majority"),
        (lambda output: output.update(complete_gaps=-4), "complete_gaps is -4, not a non-negative int"),
        (lambda output: output["label_totals"][0].update(votes=-1), "novel votes is -1, not a non-negative int"),
    ],
    ids=["totals-reversed", "totals-missing-label", "zero-denominator", "negative-denominator", "unknown-majority", "unanimous-without-majority", "negative-complete", "negative-votes"],
)
def test_a_malformed_output_fails_form(change, words: str) -> None:
    output = gold(EDGE)
    change(output)
    found = verdict(EDGE, output)
    assert failed(found) == ["form"] and unchecked(found) == ["agreement-exact"]
    assert found["valid"] is False and found["score"] == 0.0
    assert found["message"] == f"form: {words}"


@pytest.mark.parametrize(
    ("change", "words"),
    [
        (lambda gaps: gaps.insert(0, gaps.pop(1)), "gaps are not sorted by gap_id: 'G02' comes before 'G01'"),
        (lambda gaps: gaps.insert(1, copy.deepcopy(gaps[0])), "gap 'G01' is listed 2 times"),
        (lambda gaps: gaps.append({"gap_id": "G11", "majority": None, "unanimous": False}), "gap 'G11' is not a gap of the table"),
        (lambda gaps: gaps.pop(), "gap 'G10' is missing"),
    ],
    ids=["unsorted", "duplicate", "unknown", "missing"],
)
def test_wrong_gaps_fail_the_gaps_check(change, words: str) -> None:
    output = gold(EDGE)
    change(output["gaps"])
    found = verdict(EDGE, output)
    assert failed(found) == ["gaps"] and unchecked(found) == ["agreement-exact"] and found["score"] == 0.0
    assert found["message"] == f"gaps: {words}"


def test_a_bool_where_an_int_belongs_is_refused_when_built_and_by_form() -> None:
    with pytest.raises(ValueError, match="is not a int: True"):
        build_output({**gold(EDGE), "complete_gaps": True}, AgreementOutput)
    output = build_output(gold(EDGE), AgreementOutput)
    output.label_totals[0].votes = True
    output.kappa.denominator = True
    found = verifier.verify_task(TASK, build_output(EDGE, AgreementInput), output, reference_for(EDGE), ".")
    assert failed(found) == ["form"] and found["score"] == 0.0
    assert found["message"] == "form: novel votes is True, not a non-negative int; kappa's numerator and denominator must be ints, not -1 and True"


@pytest.mark.parametrize(
    ("echo", "words"),
    [({"dataset": "standard"}, "dataset 'standard'"), ({"raters": ["R1", "R2", "R3"]}, "raters ['R1', 'R2', 'R3']")],
)
def test_a_wrong_echo_fails(echo: dict, words: str) -> None:
    found = verdict(EDGE, {**gold(EDGE), **echo})
    assert failed(found) == ["echo"] and found["score"] == 0.0
    assert found["message"] == f"echo: The output says {words}: copy dataset and raters from the task"


@pytest.mark.parametrize(
    ("raters", "words"),
    [
        (["R2", "R1"], "raters: selected raters are not sorted ascending: 'R2' comes before 'R1'"),
        (["R1", "R1"], "raters: selected rater 'R1' is listed more than once"),
        (["R1"], "raters must name at least 2 raters, not 1"),
        (["R1", "R9"], "raters: 'R9' is not a rater of the table"),
    ],
    ids=["unsorted", "duplicate", "one-rater", "unknown"],
)
def test_a_bad_selection_fails_the_task_and_the_answer_key(raters: list, words: str) -> None:
    task = task_for("edge-cases", raters)
    with pytest.raises(ValueError, match="raters"):
        pin_for(task)
    found = verdict(task, {**gold(EDGE_SUBSET), "raters": raters}, reference=reference_for(EDGE_SUBSET))
    assert failed(found) == ["answer-key", "task-input"] and found["score"] == 0.0
    assert found["details"]["constraints"][1]["message"] == words
    shape_only = verifier.verify_input("pin_agreement", build_output(task, AgreementInput))
    assert shape_only["valid"] is (raters == ["R1", "R9"]), "verify_input checks the shape, not the table"


def test_no_answer_key_fails_and_leaves_the_data_checks_unchecked() -> None:
    found = verdict(EDGE, gold(EDGE), reference=None)
    assert failed(found) == ["answer-key"] and unchecked(found) == ["form", "gaps", "agreement-exact"]
    assert found["message"] == "answer-key: No answer key: pin_agreement never pinned the table"


def tampered(change) -> PinOutput:
    pin = plain_output(pin_for(EDGE))
    change(pin)
    return build_output(pin, PinOutput)


@pytest.mark.parametrize(
    ("change", "words"),
    [
        (lambda pin: pin["expected"].update(kappa={"numerator": 1, "denominator": 7}), "disagrees with the rules applied to its own table"),
        (lambda pin: pin["gaps"][0]["ratings"].update(R1="perhaps"), "malformed: gap G01's rating by R1 is 'perhaps'"),
        (lambda pin: pin["gaps"][0]["ratings"].update(R9="novel"), "malformed: gap G01 is rated by 'R9'"),
        (lambda pin: pin["gaps"].reverse(), "malformed: gap ids are not sorted ascending"),
        (lambda pin: pin.update(labels=["novel"]), "malformed: a table needs at least 2 labels, not 1"),
        (lambda pin: pin.update(gaps=[]), "malformed: the table has no gaps"),
        (lambda pin: pin["expected"].update(raters=["R1", "R2"]), "echoes another dataset or raters"),
        (lambda pin: pin.update(raters=["R2", "R4"]), "is for dataset edge-cases with raters R2, R4, not dataset edge-cases with raters R1, R2, R3, R4"),
    ],
)
def test_a_tampered_answer_key_fails(change, words: str) -> None:
    found = verdict(EDGE, gold(EDGE), reference=tampered(change))
    assert failed(found)[0] == "answer-key" and found["score"] == 0.0
    assert words in found["details"]["constraints"][0]["message"]


def test_the_answer_key_recomputes_from_raw_ratings_not_its_expected_output() -> None:
    wrong = with_fields(gold(EDGE), {"kappa": kappa(1, 7)})
    found = verdict(EDGE, wrong, reference=tampered(lambda pin: pin["expected"].update(kappa={"numerator": 1, "denominator": 7})))
    assert failed(found) == ["answer-key"] and found["score"] == 0.0


def test_pin_agreement_calls_are_checked() -> None:
    given = build_output(EDGE, AgreementInput)
    assert verifier.verify_input("pin_agreement", given)["valid"] is True
    pin = reference_for(EDGE)
    found = verifier.verify_output("pin_agreement", given, pin, ".")
    assert found["valid"] is True and found["details"] == {"gaps": 10, "complete_gaps": 4}
    assert verifier.verify_output("pin_agreement", build_output(EDGE_SUBSET, AgreementInput), pin, ".")["valid"] is False


def test_get_ratings_calls_are_checked(tmp_path) -> None:
    given = build_output({"dataset": "edge-cases"}, DatasetInput)
    assert verifier.verify_input("get_ratings", given)["valid"] is True
    output = build_output(plain_output(get_ratings(given, tmp_path)), RatingsOutput)
    found = verifier.verify_output("get_ratings", given, output, ".")
    assert found["valid"] is True and found["details"] == {"labels": 3, "raters": 4, "gaps": 10, "ratings": 32}
    assert verifier.verify_output("get_ratings", given, RatingsOutput(labels=output.labels, raters=output.raters, gaps=[]), ".")["valid"] is False
    output.gaps[3].ratings["R2"] = "maybe"
    assert "'maybe', which is not a label" in verifier.verify_output("get_ratings", given, output, ".")["message"]


def test_the_pin_tool_refuses_a_bad_selection_directly(tmp_path) -> None:
    with pytest.raises(ValueError, match="at least 2 raters"):
        pin_agreement(AgreementInput(dataset=Dataset.SMALL, raters=["R1"]), tmp_path)


def test_the_suggested_queries_are_valid_selections() -> None:
    for dataset, picks in QUERIES.items():
        raters = load(Dataset(dataset))[1]
        assert picks[0] == raters and picks[1] in selections(dataset) and picks[1] != raters
