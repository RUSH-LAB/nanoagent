import pytest
from slimconfig import build_output

import verifier
from contract import (
    AuditCashBridgeInput,
    AuditCashBridgeOutput,
    AuditStatus,
    BridgeField,
    BridgeIssue,
    ListCashRecordsInput,
    ReadCashRecordInput,
)
from plugin import list_cash_records, read_cash_record


def given(
    company="Aurora Media", opening="100", operating="50", investing="-20", financing="10", fx="-5", closing="135"
):
    return AuditCashBridgeInput(company, "FY2024", opening, operating, investing, financing, fx, closing)


def check(arguments, output):
    return verifier.verify_task("audit-cash-bridge", arguments, output, None, ".")


def issue(field, proposed, authoritative, source):
    return BridgeIssue(field, proposed, authoritative, source)


def test_no_error_bridge_and_negative_flows():
    answer = AuditCashBridgeOutput(AuditStatus.NO_MISMATCHES, [], "135", "0")
    assert check(given(), answer)["valid"] is True
    beacon = given("Beacon Labs", "0", "-10", "-20", "50", "0", "20")
    assert check(beacon, AuditCashBridgeOutput(AuditStatus.NO_MISMATCHES, [], "20", "0"))["valid"] is True


def test_single_error_and_residual():
    answer = AuditCashBridgeOutput(
        AuditStatus.MISMATCHES_FOUND, [issue(BridgeField.OPERATING, "40", "50", "AM24-OP")], "135", "10"
    )
    assert check(given(operating="40"), answer)["valid"] is True


def test_multiple_errors_are_complete_and_ordered():
    issues = [
        issue(BridgeField.INVESTING, "-25", "-20", "AM24-INV"),
        issue(BridgeField.FX_EFFECT, "0", "-5", "AM24-FX"),
        issue(BridgeField.CLOSING_CASH, "130", "135", "AM24-CLOSE"),
    ]
    answer = AuditCashBridgeOutput(AuditStatus.MISMATCHES_FOUND, issues, "135", "-5")
    assert check(given(investing="-25", fx="0", closing="130"), answer)["valid"] is True
    assert (
        check(
            given(investing="-25", fx="0", closing="130"),
            AuditCashBridgeOutput(AuditStatus.MISMATCHES_FOUND, issues[:-1], "135", "-5"),
        )["valid"]
        is False
    )


def test_internally_balanced_but_factually_wrong():
    issues = [
        issue(BridgeField.OPENING_CASH, "110", "100", "AM24-OPEN"),
        issue(BridgeField.CLOSING_CASH, "145", "135", "AM24-CLOSE"),
    ]
    assert (
        check(
            given(opening="110", closing="145"), AuditCashBridgeOutput(AuditStatus.MISMATCHES_FOUND, issues, "135", "0")
        )["valid"]
        is True
    )


def test_duplicate_wrong_correction_and_missing_rejected():
    one = issue(BridgeField.OPERATING, "40", "50", "AM24-OP")
    assert (
        check(given(operating="40"), AuditCashBridgeOutput(AuditStatus.MISMATCHES_FOUND, [one, one], "135", "10"))[
            "valid"
        ]
        is False
    )
    wrong = issue(BridgeField.OPERATING, "40", "55", "AM24-OP")
    assert (
        check(given(operating="40"), AuditCashBridgeOutput(AuditStatus.MISMATCHES_FOUND, [wrong], "135", "10"))["valid"]
        is False
    )
    assert check(given(), None)["valid"] is False


def test_malformed_decimal_and_unknown_bridge_rejected():
    assert (
        check(given(operating="not-decimal"), AuditCashBridgeOutput(AuditStatus.NO_MISMATCHES, [], "135", "0"))["valid"]
        is False
    )
    assert (
        check(given(company="Unknown"), AuditCashBridgeOutput(AuditStatus.NO_MISMATCHES, [], "", ""))["valid"] is False
    )


def test_malformed_output_contract_rejected():
    with pytest.raises(ValueError, match="missing field"):
        build_output({"status": "no_mismatches", "issues": []}, AuditCashBridgeOutput)
    with pytest.raises(ValueError, match="not a valid AuditStatus"):
        build_output(
            {
                "status": "balanced",
                "issues": [],
                "corrected_closing_cash": "135",
                "proposed_residual": "0",
            },
            AuditCashBridgeOutput,
        )


def test_tools_and_fixture_boundaries():
    listed_given = ListCashRecordsInput("Aurora Media")
    listed = list_cash_records(listed_given)
    assert (
        len(listed.records) == 6
        and verifier.verify_output("list_cash_records", listed_given, listed, ".")["valid"] is True
    )
    read_given = ReadCashRecordInput("AM24-INV")
    read = read_cash_record(read_given)
    assert (
        "-20 USD million" in read.excerpt
        and verifier.verify_output("read_cash_record", read_given, read, ".")["valid"] is True
    )
    with pytest.raises(ValueError, match="unknown source_id"):
        read_cash_record(ReadCashRecordInput("NOPE"))
    from decimal import Decimal

    from verifier.fixtures import FIELDS, RECORDS, bridge

    assert len(RECORDS) == 24 and len({r["source_id"] for r in RECORDS}) == 24
    for company in ("Aurora Media", "Beacon Labs", "Cedar Shipping", "Delta Arts"):
        rows = {r["field"]: Decimal(r["value"]) for r in bridge(company, "FY2024")}
        assert rows[FIELDS[5]] == sum((rows[field] for field in FIELDS[:5]), Decimal(0))


def test_deterministic_verdict():
    answer = AuditCashBridgeOutput(AuditStatus.NO_MISMATCHES, [], "135", "0")
    assert check(given(), answer) == check(given(), answer)
