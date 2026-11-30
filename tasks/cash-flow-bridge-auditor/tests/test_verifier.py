import verifier
from contract import AuditCashBridgeInput, AuditCashBridgeOutput, AuditStatus


def test_independent_expected_example():
    given = AuditCashBridgeInput("Aurora Media", "FY2024", "100", "50", "-20", "10", "-5", "135")
    assert (
        verifier.verify_task(
            "audit-cash-bridge", given, AuditCashBridgeOutput(AuditStatus.NO_MISMATCHES, [], "135", "0"), None, "."
        )["valid"]
        is True
    )


def rejected(**replacement):
    values = {
        "company": "Aurora Media",
        "fiscal_year": "FY2024",
        "opening_cash": "100",
        "operating": "50",
        "investing": "-20",
        "financing": "10",
        "fx_effect": "-5",
        "closing_cash": "135",
    }
    values.update(replacement)
    given = AuditCashBridgeInput(**values)
    made = AuditCashBridgeOutput(AuditStatus.NO_MISMATCHES, [], "135", "0")
    verdict = verifier.verify_task("audit-cash-bridge", given, made, None, ".")
    assert verdict["valid"] is False
    assert verdict["score"] == 0.0
    assert verdict["message"].startswith("every proposed amount must be a finite ASCII decimal")


def test_independently_specified_nonfinite_amounts_are_rejected_without_crashing():
    for field in ("opening_cash", "operating", "investing", "financing", "fx_effect", "closing_cash"):
        for nonfinite in ("NaN", "sNaN", "Infinity", "-Infinity"):
            rejected(**{field: nonfinite})


def test_independently_specified_amount_limits_are_enforced():
    for outside_limit in (
        "1000000000000000001",
        "-1000000000000000001",
        "0.0000000000000000001",
        "1e-19",
        "1" * 65,
    ):
        rejected(operating=outside_limit)


def test_independently_specified_extreme_exponents_are_rejected_without_crashing():
    for extreme_exponent in ("1e999999999", "0e999999999", "0e-999999999"):
        rejected(operating=extreme_exponent)
