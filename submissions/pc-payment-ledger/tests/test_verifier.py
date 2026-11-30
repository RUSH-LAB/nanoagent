from copy import deepcopy
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import LedgerInput, LedgerOutput
from plugin.core import reconcile_ledger
from tests.cases import CASES, event


def typed(case=0):
    return build_output(CASES[case]["arguments"], LedgerInput), build_output(CASES[case]["expected"], LedgerOutput)


@pytest.mark.parametrize("case", range(len(CASES)))
def test_independent_hand_calculated_cases(case):
    given, expected = typed(case)
    assert plain_output(reconcile_ledger(given, Path("."))) == plain_output(expected)
    assert verifier.verify_input("reconcile_ledger", given)["valid"]
    assert verifier.verify_output("reconcile_ledger", given, expected, ".")["valid"]
    assert verifier.verify_task("reconcile-ledger", given, expected, None, ".")["valid"]
    assert verifier.verify_task("reconcile-ledger-local", given, expected, None, ".")["valid"]


@pytest.mark.parametrize(
    "field,value",
    [
        ("expected_cents", 999),
        ("paid_cents", 501),
        ("balance_cents", 501),
        ("status", "overpaid"),
        ("claim_id", "absent"),
        ("included_event_ids", ["p1"]),
        ("included_event_ids", ["p1", "p2", "p2"]),
        ("excluded_event_ids", []),
        ("duplicate_event_ids", []),
    ],
)
def test_rejects_corrupted_but_typed_output(field, value):
    given, _ = typed()
    output = deepcopy(CASES[0]["expected"])
    output["balances"][0][field] = value
    assert not verifier.verify_task("reconcile-ledger", given, build_output(output, LedgerOutput), None, ".")["valid"]


@pytest.mark.parametrize(
    "output", [None, {}, [], {"balances": None}, {"balances": [None]}, {"balances": [], "extra": 0}]
)
def test_missing_or_malformed_output_rejected_by_contract(output):
    with pytest.raises((ValueError, TypeError)):
        build_output(output, LedgerOutput)


@pytest.mark.parametrize("amount", [True, False, 10.0, "10", None])
def test_cents_types_are_strict(amount):
    data = deepcopy(CASES[0]["arguments"])
    data["claims"][0]["expected_cents"] = amount
    with pytest.raises((ValueError, TypeError)):
        build_output(data, LedgerInput)


@pytest.mark.parametrize(
    "change",
    [
        "bad_date",
        "impossible_date",
        "duplicate_claim",
        "negative_expected",
        "oversize_amount",
        "unknown_claim",
        "zero_payment",
        "negative_payment",
        "conflicting_id",
        "partial_reversal",
        "missing_target",
        "reversal_of_reversal",
        "double_reversal",
        "earlier_reversal",
        "cross_claim",
        "payment_reference",
        "empty_claim_id",
        "empty_event_id",
    ],
)
def test_invalid_semantics_fail_closed_in_tool_and_verifier(change):
    data = deepcopy(CASES[0]["arguments"])
    if change == "bad_date":
        data["as_of"] = "2026-2-02"
    elif change == "impossible_date":
        data["as_of"] = "2026-02-29"
    elif change == "duplicate_claim":
        data["claims"].append(data["claims"][0])
    elif change == "negative_expected":
        data["claims"][0]["expected_cents"] = -1
    elif change == "oversize_amount":
        data["events"][0]["amount_cents"] = 10**12 + 1
    elif change == "unknown_claim":
        data["events"][0]["claim_id"] = "x"
    elif change == "zero_payment":
        data["events"][0]["amount_cents"] = 0
    elif change == "negative_payment":
        data["events"][0]["amount_cents"] = -1
    elif change == "conflicting_id":
        data["events"][1]["amount_cents"] = 301
    elif change == "partial_reversal":
        data["events"].append(event("r", 299, kind="reversal", reverses="p1"))
    elif change == "missing_target":
        data["events"].append(event("r", 300, kind="reversal", reverses="none"))
    elif change == "reversal_of_reversal":
        data["events"] += [
            event("r", 300, kind="reversal", reverses="p1"),
            event("rr", 300, kind="reversal", reverses="r"),
        ]
    elif change == "double_reversal":
        data["events"] += [
            event("r", 300, kind="reversal", reverses="p1"),
            event("rr", 300, kind="reversal", reverses="p1"),
        ]
    elif change == "earlier_reversal":
        data["events"].append(event("r", 300, date="2026-10-31", kind="reversal", reverses="p1"))
    elif change == "cross_claim":
        data["events"].append(event("r", 300, claim="b", kind="reversal", reverses="p1"))
    elif change == "payment_reference":
        data["events"][0]["reverses_id"] = "p2"
    elif change == "empty_claim_id":
        data["claims"][0]["claim_id"] = ""
    elif change == "empty_event_id":
        data["events"][0]["event_id"] = ""
    given = build_output(data, LedgerInput)
    assert not verifier.verify_input("reconcile_ledger", given)["valid"]
    with pytest.raises(ValueError):
        reconcile_ledger(given, Path("."))


def test_missing_and_repeated_result_claims_rejected():
    given, expected = typed()
    expected.balances.pop()
    assert not verifier.verify_task("reconcile-ledger", given, expected, None, ".")["valid"]
    _, expected = typed()
    expected.balances[1] = expected.balances[0]
    assert not verifier.verify_output("reconcile_ledger", given, expected, ".")["valid"]


def test_order_is_not_part_of_correctness():
    given, expected = typed()
    given.events.reverse()
    expected.balances.reverse()
    expected.balances[1].included_event_ids.reverse()
    assert verifier.verify_task("reconcile-ledger", given, expected, None, ".")["valid"]


@pytest.mark.parametrize("date", ["2024-02-29", "2000-02-29", "0001-01-01", "9999-12-31"])
def test_valid_date_boundaries(date):
    given = build_output({"as_of": date, "claims": [], "events": []}, LedgerInput)
    assert verifier.verify_input("reconcile_ledger", given)["valid"]


def test_same_day_reversal_and_exact_duplicate_reversal():
    data = {
        "as_of": "2026-11-01",
        "claims": [{"claim_id": "a", "expected_cents": 0}],
        "events": [
            event("r", 1, kind="reversal", reverses="p"),
            event("p", 1),
            event("r", 1, kind="reversal", reverses="p"),
        ],
    }
    given = build_output(data, LedgerInput)
    output = reconcile_ledger(given, Path("."))
    assert output.balances[0].paid_cents == 0
    assert output.balances[0].duplicate_event_ids == ["r"]
    assert verifier.verify_task("reconcile-ledger", given, output, None, ".")["valid"]


def test_verdict_determinism_and_unknown_names():
    given, expected = typed()
    first = verifier.verify_task("reconcile-ledger", given, expected, None, ".")
    assert first == verifier.verify_task("reconcile-ledger", given, expected, None, ".")
    assert not verifier.verify_input("unknown", given)["valid"]
    assert not verifier.verify_task("unknown", given, expected, None, ".")["valid"]
    assert not verifier.verify_task("reconcile-ledger", given, None, None, ".")["valid"]
