"""Ground-truth examples, exhaustive small formulas, scaling, and forged certificates."""

import copy
import itertools
import json
from dataclasses import replace
from pathlib import Path

import pytest
from slimconfig import build_output

import verifier
from contract import ArgumentInput, ArgumentOutput, Proposition, Statement, TruthValue, Validity
from plugin.formulas import prepare
from plugin.logic import SearchLimit, evaluate_argument, solve
from verifier.formulas import evaluate, program

CASES = Path(__file__).parent / "cases"


def argument(premises, conclusion, names=("P", "Q")):
    return ArgumentInput(
        [Proposition(name, "Proposition " + name) for name in names],
        [Statement(text, text) for text in premises],
        Statement(conclusion, conclusion),
    )


@pytest.mark.parametrize("path", sorted(CASES.glob("*.input.json")), ids=lambda path: path.stem)
def test_hand_calculated_cases(path, tmp_path):
    given = build_output(json.loads(path.read_text()), ArgumentInput)
    before = copy.deepcopy(given)
    expected = json.loads(path.with_name(path.name.replace(".input.", ".expected.")).read_text())
    made = evaluate_argument(given, tmp_path)
    assert made.validity.value == expected["validity"]
    assert made.premises_consistent == expected["premises_consistent"]
    assert verifier.verify_input("evaluate_argument", given)["valid"]
    assert verifier.verify_output("evaluate_argument", given, made, "")["valid"]
    assert verifier.verify_task("argument-validity", given, made, None, "")["valid"]
    assert given == before and not list(tmp_path.iterdir())


@pytest.mark.parametrize(
    "field",
    [
        "argument",
        "validity",
        "premises_consistent",
        "counterexample",
        "consistency_witness",
        "validity_certificate",
        "inconsistency_certificate",
    ],
)
def test_every_output_field_is_checked(field, tmp_path):
    given = argument(["P -> Q", "P"], "Q")
    made = evaluate_argument(given, tmp_path)
    wrong = {
        "argument": replace(given, conclusion=Statement("not Q", "not Q")),
        "validity": Validity.INVALID,
        "premises_consistent": False,
        "counterexample": [TruthValue("P", True), TruthValue("Q", False)],
        "consistency_witness": [],
        "validity_certificate": [],
        "inconsistency_certificate": [0],
    }
    result = verifier.verify_task("argument-validity", given, replace(made, **{field: wrong[field]}), None, "")
    assert not result["valid"] and result["score"] == 0


@pytest.mark.parametrize("proof", [[], [0], [1, 0], [999, 0, 0], [-1, 0, 0], [1, 0, 0, 0]])
def test_forged_or_incomplete_proof_fails(proof, tmp_path):
    given = argument(["P or Q", "not P or Q", "P or not Q"], "P and Q")
    made = evaluate_argument(given, tmp_path)
    assert len(made.validity_certificate) > 1
    assert not verifier.verify_task("argument-validity", given, replace(made, validity_certificate=proof), None, "")[
        "valid"
    ]


def test_a_different_correct_proof_is_accepted(tmp_path):
    given = argument(["P or Q", "not P or Q", "P or not Q"], "P and Q")
    made = evaluate_argument(given, tmp_path)
    assert verifier.verify_task("argument-validity", given, replace(made, validity_certificate=[2, 0, 0]), None, "")[
        "valid"
    ]


def test_any_genuine_counterexample_is_accepted(tmp_path):
    given = argument([], "P and Q")
    made = evaluate_argument(given, tmp_path)
    changed = replace(made, counterexample=[TruthValue("Q", False), TruthValue("P", True)])
    assert verifier.verify_task("argument-validity", given, changed, None, "")["valid"]


@pytest.mark.parametrize(
    "rows",
    [
        [],
        [TruthValue("P", False)],
        [TruthValue("P", False), TruthValue("P", False)],
        [TruthValue("P", True), TruthValue("Q", True)],
        [TruthValue("P", False), TruthValue("Ghost", True)],
    ],
)
def test_fake_counterexamples_fail(rows, tmp_path):
    given = argument(["P -> Q", "Q"], "P")
    made = evaluate_argument(given, tmp_path)
    assert not verifier.verify_task("argument-validity", given, replace(made, counterexample=rows), None, "")["valid"]


FORMULAS = [
    ("not P and Q", lambda p, q, r: (not p) and q),
    ("not (P and Q)", lambda p, q, r: not (p and q)),
    ("P or Q and R", lambda p, q, r: p or (q and r)),
    ("P -> Q -> R", lambda p, q, r: (not p) or (not q) or r),
    ("(P -> Q) -> R", lambda p, q, r: not ((not p) or q) or r),
    ("P <-> Q", lambda p, q, r: p == q),
    ("P xor Q", lambda p, q, r: p != q),
    ("P iff Q iff R", lambda p, q, r: (p == q) == r),
    ("¬P ∨ (Q ∧ R)", lambda p, q, r: (not p) or (q and r)),
    ("!(P => Q) | R", lambda p, q, r: not ((not p) or q) or r),
    ("(P xor Q) <-> (not R)", lambda p, q, r: (p != q) == (not r)),
    ("TRUE and (FALSE or P)", lambda p, q, r: p),
]


@pytest.mark.parametrize("formula,meaning", FORMULAS, ids=[item[0] for item in FORMULAS])
def test_connectives_against_exhaustive_truth_tables(formula, meaning, tmp_path):
    instructions, _ = program(formula, {"P", "Q", "R"})
    assignments = list(itertools.product([False, True], repeat=3))
    for values in assignments:
        assert evaluate(instructions, dict(zip(["P", "Q", "R"], values))) == meaning(*values)
        # Fix all original propositions as premises and verify the solver's result.
        premises = [name if truth else "not " + name for name, truth in zip(["P", "Q", "R"], values)]
        given = argument(premises, formula, ["P", "Q", "R"])
        made = evaluate_argument(given, tmp_path)
        assert (made.validity == Validity.VALID) == meaning(*values)
        assert verifier.verify_task("argument-validity", given, made, None, "")["valid"]


@pytest.mark.parametrize(
    "formula",
    [
        "",
        " ",
        "P and",
        "(P",
        "P)",
        "P Q",
        "P++Q",
        "P;Q",
        "P.__class__",
        "__import__('os')",
        "P and and Q",
        "forall X",
        "Human(P)",
        "P < Q",
        "()",
        "not",
        "P not Q",
    ],
)
def test_malformed_or_out_of_scope_formula_is_rejected(formula):
    given = argument([], formula)
    assert not verifier.verify_input("evaluate_argument", given)["valid"]
    with pytest.raises(ValueError):
        prepare(given)


def test_declared_size_boundaries_and_long_reasoning_chain(tmp_path):
    names = [f"P{i}" for i in range(256)]
    premises = [names[0]] + [f"{a} -> {b}" for a, b in itertools.pairwise(names)]
    given = argument(premises, names[-1], names)
    made = evaluate_argument(given, tmp_path)
    assert made.validity == Validity.VALID and made.premises_consistent
    assert verifier.verify_task("argument-validity", given, made, None, "")["valid"]
    # A naive truth table for this input would have 2**256 rows.
    given = argument(["P"] * 512, "P", ["P"])
    assert verifier.verify_task("argument-validity", given, evaluate_argument(given, tmp_path), None, "")["valid"]
    with pytest.raises(ValueError):
        prepare(argument(["P"] * 513, "P", ["P"]))
    with pytest.raises(ValueError):
        prepare(argument([], "P0", [f"P{i}" for i in range(257)]))


def test_formula_depth_boundaries(tmp_path):
    for formula in ["(" * 64 + "P" + ")" * 64, "not " * 63 + "P"]:
        given = argument([], formula, ["P"])
        assert verifier.verify_task("argument-validity", given, evaluate_argument(given, tmp_path), None, "")["valid"]
    for formula in ["(" * 65 + "P" + ")" * 65, "not " * 64 + "P"]:
        given = argument([], formula, ["P"])
        with pytest.raises(ValueError):
            prepare(given)
        assert not verifier.verify_input("evaluate_argument", given)["valid"]


def test_search_budget_failure_is_not_a_validity_judgement():
    with pytest.raises(SearchLimit, match="no validity claim"):
        solve([[1, 2], [1, -2], [-1, 2], [-1, -2]], 2, max_nodes=1)


def test_contradictions_do_not_get_reported_as_consistent(tmp_path):
    given = argument(["P", "not P"], "Q")
    made = evaluate_argument(given, tmp_path)
    assert made.validity == Validity.VALID and not made.premises_consistent
    assert made.inconsistency_certificate and not made.consistency_witness
    assert verifier.verify_task("argument-validity", given, made, None, "")["valid"]


def test_contract_types_and_missing_results(tmp_path):
    raw = {"propositions": [], "premises": []}
    with pytest.raises((ValueError, TypeError)):
        build_output(raw, ArgumentInput)
    given = argument([], "TRUE", [])
    made = evaluate_argument(given, tmp_path)
    from slimconfig import plain_output

    malformed = plain_output(made)
    malformed["premises_consistent"] = "yes"
    with pytest.raises((ValueError, TypeError)):
        build_output(malformed, ArgumentOutput)
    assert not verifier.verify_task("argument-validity", given, None, None, "")["valid"]
    assert not verifier.verify_input("unknown", given)["valid"]


def test_premise_order_does_not_change_validity(tmp_path):
    given = argument(["P or Q", "not P or Q", "P or not Q"], "P and Q")
    for premises in itertools.permutations(given.premises):
        trial = replace(given, premises=list(premises))
        made = evaluate_argument(trial, tmp_path)
        assert made.validity == Validity.VALID
        assert verifier.verify_task("argument-validity", trial, made, None, "")["valid"]


def test_792_arguments_against_independent_truth_table_ground_truth(tmp_path):
    valuations = list(itertools.product([False, True], repeat=3))
    for first, second in itertools.combinations(FORMULAS, 2):
        for conclusion, conclusion_meaning in FORMULAS:
            satisfying = [values for values in valuations if first[1](*values) and second[1](*values)]
            expected_valid = all(conclusion_meaning(*values) for values in satisfying)
            given = argument([first[0], second[0]], conclusion, ["P", "Q", "R"])
            made = evaluate_argument(given, tmp_path)
            assert (made.validity == Validity.VALID) == expected_valid
            assert made.premises_consistent == bool(satisfying)
            assert verifier.verify_task("argument-validity", given, made, None, "")["valid"]


@pytest.mark.parametrize(
    "mutation",
    [
        "duplicate",
        "reserved",
        "blank_name",
        "long_name",
        "blank_meaning",
        "multiline_meaning",
        "unknown_atom",
        "blank_statement",
    ],
)
def test_invalid_argument_metadata(mutation):
    given = argument(["P"], "Q")
    if mutation == "duplicate":
        given.propositions[1] = Proposition("P", "Another P")
    elif mutation == "reserved":
        given.propositions[0] = Proposition("and", "A keyword")
    elif mutation == "blank_name":
        given.propositions[0] = Proposition("", "Blank name")
    elif mutation == "long_name":
        given.propositions[0] = Proposition("X" * 33, "Long name")
    elif mutation == "blank_meaning":
        given.propositions[0] = Proposition("P", " ")
    elif mutation == "multiline_meaning":
        given.propositions[0] = Proposition("P", "two\nlines")
    elif mutation == "unknown_atom":
        given.conclusion = Statement("R", "R")
    else:
        given.conclusion = Statement(" ", "Q")
    with pytest.raises(ValueError):
        prepare(given)
    assert not verifier.verify_input("evaluate_argument", given)["valid"]
