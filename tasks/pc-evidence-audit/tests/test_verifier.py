from copy import deepcopy
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import AuditInput, AuditOutput
from plugin.core import audit_evidence
from tests.cases import CASES, fact


def typed(case=0):
    return build_output(CASES[case]["arguments"], AuditInput), build_output(CASES[case]["expected"], AuditOutput)


@pytest.mark.parametrize("case", range(len(CASES)))
def test_hand_specified_cases(case):
    given, expected = typed(case)
    assert plain_output(audit_evidence(given, Path("."))) == plain_output(expected)
    assert verifier.verify_input("audit_evidence", given)["valid"]
    assert verifier.verify_output("audit_evidence", given, expected, ".")["valid"]
    assert verifier.verify_task("audit-evidence", given, expected, None, ".")["valid"]
    assert verifier.verify_task("audit-evidence-local", given, expected, None, ".")["valid"]


@pytest.mark.parametrize("index", range(8))
def test_wrong_status_for_each_failure_and_success(index):
    given, expected = typed()
    data = plain_output(expected)
    data["findings"][index]["status"] = "supported" if index else "value_mismatch"
    assert not verifier.verify_task("audit-evidence", given, build_output(data, AuditOutput), None, ".")["valid"]


@pytest.mark.parametrize(
    "change",
    ["missing", "duplicate", "unknown", "wrong-value", "duplicate-values", "supported-count", "rejected-count"],
)
def test_corrupted_complete_output_rejected(change):
    given, expected = typed()
    if change == "missing":
        expected.findings.pop()
    elif change == "duplicate":
        expected.findings[1] = expected.findings[0]
    elif change == "unknown":
        expected.findings[0].fact_id = "unknown"
    elif change == "wrong-value":
        expected.findings[0].observed_values = ["999"]
    elif change == "duplicate-values":
        expected.findings[0].observed_values = ["100", "100"]
    elif change == "supported-count":
        expected.supported_count += 1
    elif change == "rejected-count":
        expected.rejected_count -= 1
    assert not verifier.verify_task("audit-evidence", given, expected, None, ".")["valid"]


@pytest.mark.parametrize(
    "data",
    [
        None,
        {},
        [],
        {"findings": [], "supported_count": 0},
        {"findings": [], "supported_count": True, "rejected_count": 0},
        {"findings": [], "supported_count": 0.0, "rejected_count": 0},
        {"findings": [], "supported_count": 0, "rejected_count": 0, "extra": "x"},
    ],
)
def test_missing_and_malformed_outputs_rejected_by_contract(data):
    with pytest.raises((TypeError, ValueError)):
        build_output(data, AuditOutput)


@pytest.mark.parametrize(
    "change",
    [
        "duplicate-document",
        "duplicate-page",
        "negative-page",
        "duplicate-fact",
        "invalid-key",
        "multiline-value",
        "empty-document-id",
        "empty-fact-id",
        "oversize-value",
        "oversize-quote",
        "zero-fact-page",
    ],
)
def test_bad_semantic_inputs_fail_closed(change):
    data = deepcopy(CASES[0]["arguments"])
    if change == "duplicate-document":
        data["documents"].append(data["documents"][0])
    elif change == "duplicate-page":
        data["documents"][0]["pages"].append(data["documents"][0]["pages"][0])
    elif change == "negative-page":
        data["documents"][0]["pages"][0]["page"] = -1
    elif change == "duplicate-fact":
        data["facts"].append(data["facts"][0])
    elif change == "invalid-key":
        data["facts"][0]["key"] = "a b"
    elif change == "multiline-value":
        data["facts"][0]["value"] = "100\nlimit=900"
    elif change == "empty-document-id":
        data["documents"][0]["document_id"] = ""
    elif change == "empty-fact-id":
        data["facts"][0]["fact_id"] = ""
    elif change == "oversize-value":
        data["facts"][0]["value"] = "x" * 2001
    elif change == "oversize-quote":
        data["facts"][0]["quote"] = "x" * 4001
    elif change == "zero-fact-page":
        data["facts"][0]["page"] = 0
    given = build_output(data, AuditInput)
    assert not verifier.verify_input("audit_evidence", given)["valid"]
    with pytest.raises(ValueError):
        audit_evidence(given, Path("."))


@pytest.mark.parametrize("page", [True, 1.0, "1", None])
def test_page_type_is_strict(page):
    data = deepcopy(CASES[0]["arguments"])
    data["facts"][0]["page"] = page
    with pytest.raises((TypeError, ValueError)):
        build_output(data, AuditInput)


@pytest.mark.parametrize(
    "source,quote,value,status",
    [
        ("key= A ", "key= A ", " A ", "supported"),
        ("key= A ", "key=A", "A", "quote_mismatch"),
        ("key=1000", "key=100", "100", "quote_mismatch"),
        ("key=café", "key=café", "cafe\u0301", "value_mismatch"),
        ("key=x\r\n", "key=x", "x", "supported"),
        ("key=x\nkey=x", "key=x", "x", "supported"),
        (" key=x", " key=x", "x", "malformed_quote"),
    ],
)
def test_exact_line_and_normalization_boundaries(source, quote, value, status):
    data = {
        "documents": [{"document_id": "policy", "pages": [{"page": 1, "text": source}]}],
        "facts": [fact("f", key="key", value=value, quote=quote)],
    }
    given = build_output(data, AuditInput)
    output = audit_evidence(given, Path("."))
    assert output.findings[0].status.value == status
    assert verifier.verify_task("audit-evidence", given, output, None, ".")["valid"]


def test_source_values_and_findings_order_is_irrelevant():
    given, expected = typed(1)
    expected.findings[0].observed_values.reverse()
    assert verifier.verify_task("audit-evidence", given, expected, None, ".")["valid"]
    given, expected = typed()
    expected.findings.reverse()
    assert verifier.verify_task("audit-evidence", given, expected, None, ".")["valid"]


def test_deterministic_verdict_and_unknown_calls():
    given, expected = typed()
    first = verifier.verify_task("audit-evidence", given, expected, None, ".")
    assert first == verifier.verify_task("audit-evidence", given, expected, None, ".")
    assert not verifier.verify_input("unknown", given)["valid"]
    assert not verifier.verify_task("unknown", given, expected, None, ".")["valid"]
    assert not verifier.verify_task("audit-evidence", given, None, None, ".")["valid"]
