from copy import deepcopy

import pytest
from slimconfig import build_output

import verifier
from contract import CoverageInput, CoverageOutput
from tests.cases import BASE, CASES, EXPECTED


def verdict(arguments, output):
    return verifier.verify_task("resolve-coverage", build_output(arguments, CoverageInput),
                                build_output(output, CoverageOutput), None, ".")


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["label"])
def test_hand_calculated_cases(case):
    assert verdict(case["arguments"], case["expected"])["valid"]


def test_result_claim_order_is_irrelevant():
    output = deepcopy(EXPECTED)
    output["resolutions"].reverse()
    assert verdict(BASE, output)["valid"]


@pytest.mark.parametrize("field,value", [
    ("claim_id", "invented"), ("version_id", "v2"), ("status", "missing"),
    ("candidate_version_ids", []), ("endorsement_ids", []),
    ("conflicting_fields", ["limit_cents"]), ("terms", None),
])
def test_wrong_resolution_field_is_rejected(field, value):
    output = deepcopy(EXPECTED)
    output["resolutions"][0][field] = value
    assert not verdict(BASE, output)["valid"]


def test_single_cent_wrong_term_is_rejected():
    output = deepcopy(EXPECTED)
    output["resolutions"][0]["terms"]["deductible_cents"] += 1
    assert not verdict(BASE, output)["valid"]


@pytest.mark.parametrize("change", ["empty", "missing", "duplicate", "extra"])
def test_incomplete_or_duplicate_claims_are_rejected(change):
    output = deepcopy(EXPECTED)
    if change == "empty":
        output["resolutions"] = []
    elif change == "missing":
        output["resolutions"].pop()
    elif change == "duplicate":
        output["resolutions"][1] = deepcopy(output["resolutions"][0])
    else:
        output["resolutions"].append(deepcopy(output["resolutions"][0]))
    assert not verdict(BASE, output)["valid"]


@pytest.mark.parametrize("output", [None, {}, [], {"resolutions": "wrong"}, {"resolutions": [{}]}])
def test_missing_and_malformed_shapes_are_rejected_by_contract(output):
    with pytest.raises((TypeError, ValueError)):
        build_output(output, CoverageOutput)


@pytest.mark.parametrize("bad_date", ["2026-02-29", "1900-02-29", "2026-13-01", "0000-01-01", "2026-1-01", "2026-01-32"])
def test_invalid_event_dates_rejected(bad_date):
    given = deepcopy(BASE)
    given["claims"][0]["event_date"] = bad_date
    assert not verifier.verify_input("resolve_coverage", build_output(given, CoverageInput))["valid"]


@pytest.mark.parametrize("collection,key", [("policies", "version_id"), ("endorsements", "endorsement_id"), ("claims", "claim_id")])
def test_duplicate_source_ids_rejected(collection, key):
    given = deepcopy(BASE)
    given[collection].append(deepcopy(given[collection][0]))
    assert not verifier.verify_input("resolve_coverage", build_output(given, CoverageInput))["valid"]


@pytest.mark.parametrize("end", ["2026-01-01", "2025-12-31", "2026-02-30"])
def test_invalid_intervals_rejected(end):
    given = deepcopy(BASE)
    given["policies"][0]["effective_to"] = end
    assert not verifier.verify_input("resolve_coverage", build_output(given, CoverageInput))["valid"]


def test_endorsement_same_field_repeated_rejected():
    given = deepcopy(BASE)
    given["endorsements"][0]["overrides"] *= 2
    assert not verifier.verify_input("resolve_coverage", build_output(given, CoverageInput))["valid"]


@pytest.mark.parametrize("amount", [-1, 10**12 + 1])
def test_invalid_terms_rejected(amount):
    given = deepcopy(BASE)
    given["policies"][0]["terms"]["deductible_cents"] = amount
    assert not verifier.verify_input("resolve_coverage", build_output(given, CoverageInput))["valid"]


def test_unrecognized_tool_and_task_fail_closed():
    given = build_output(BASE, CoverageInput)
    made = build_output(EXPECTED, CoverageOutput)
    assert not verifier.verify_input("invented", given)["valid"]
    assert not verifier.verify_task("invented", given, made, None, ".")["valid"]


def test_none_submission_gets_failed_verdict():
    assert not verifier.verify_task("resolve-coverage", build_output(BASE, CoverageInput), None, None, ".")["valid"]
