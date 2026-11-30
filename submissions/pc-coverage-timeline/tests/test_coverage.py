from copy import deepcopy
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import CoverageInput
from plugin.coverage import resolve_coverage
from tests.cases import BASE, CASES


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["label"])
def test_tool_matches_hand_computed_case(case):
    assert plain_output(resolve_coverage(build_output(case["arguments"], CoverageInput), Path("."))) == case["expected"]


def test_empty_case_is_valid():
    given = build_output({"policies": [], "endorsements": [], "claims": []}, CoverageInput)
    made = resolve_coverage(given, Path("."))
    assert plain_output(made) == {"resolutions": []}
    assert verifier.verify_output("resolve_coverage", given, made, ".")["valid"]


@pytest.mark.parametrize("date", ["2000-02-29", "2024-02-29", "2026-01-01", "2026-08-01"])
def test_gregorian_dates_and_endpoint_boundaries(date):
    given = deepcopy(BASE)
    given["claims"] = [{"claim_id": "C", "policy_id": "P", "category": "health", "event_date": date}]
    typed = build_output(given, CoverageInput)
    made = resolve_coverage(typed, Path("."))
    assert verifier.verify_output("resolve_coverage", typed, made, ".")["valid"]
    if date == "2026-01-01":
        assert plain_output(made)["resolutions"][0]["version_id"] == "v1"
    if date == "2026-08-01":
        assert plain_output(made)["resolutions"][0]["endorsement_ids"] == ["e2"]


def test_different_category_does_not_match():
    given = deepcopy(BASE)
    given["claims"] = [given["claims"][0]]
    given["claims"][0]["category"] = "auto"
    made = resolve_coverage(build_output(given, CoverageInput), Path("."))
    assert plain_output(made)["resolutions"][0]["status"] == "missing"


def test_identical_simultaneous_overrides_are_compatible():
    given = deepcopy(BASE)
    endorsement = deepcopy(given["endorsements"][0])
    endorsement["endorsement_id"] = "same-value"
    given["endorsements"].append(endorsement)
    typed = build_output(given, CoverageInput)
    made = resolve_coverage(typed, Path("."))
    assert plain_output(made)["resolutions"][0]["status"] == "selected"
    assert verifier.verify_output("resolve_coverage", typed, made, ".")["valid"]


@pytest.mark.parametrize("kind", ["date", "duplicate", "negative", "oversize", "empty_override"])
def test_tool_rejects_invalid_sources(kind):
    given = deepcopy(BASE)
    if kind == "date":
        given["claims"][0]["event_date"] = "2026-02-29"
    elif kind == "duplicate":
        given["policies"].append(deepcopy(given["policies"][0]))
    elif kind == "negative":
        given["policies"][0]["terms"]["limit_cents"] = -1
    elif kind == "oversize":
        given["claims"] = given["claims"] * 334
    else:
        given["endorsements"][0]["overrides"] = []
    with pytest.raises(ValueError):
        resolve_coverage(build_output(given, CoverageInput), Path("."))
