import verifier
from contract import CalculateGrowthInput, CalculateGrowthOutput, GrowthStatus


def test_independently_specified_example():
    given = CalculateGrowthInput("Northstar Analytics", "FY2023", "FY2024", "2025-05-01")
    made = CalculateGrowthOutput(
        GrowthStatus.CALCULATED, "NA23-AMEND", "NA24-ORIG", "110000000", "132000000.00", "USD", "20.00"
    )
    assert verifier.verify_task("calculate-growth", given, made, None, ".")["valid"] is True


def rejected(arguments):
    made = CalculateGrowthOutput(GrowthStatus.MISSING_EVIDENCE, "", "", "", "", "", "")
    verdict = verifier.verify_task("calculate-growth", arguments, made, None, ".")
    assert verdict["valid"] is False
    assert verdict["score"] == 0.0
    assert verdict["message"].startswith("unsupported input:")


def test_independently_specified_invalid_dates_are_rejected():
    for cutoff in (
        "2025-99-99",
        "2025-aa-bb",
        "2025-02-30",
        "2025-04-31",
        "1900-02-29",
        "0000-01-01",
        "2025-1-01",
        "２０２５-01-01",
    ):
        rejected(CalculateGrowthInput("Northstar Analytics", "FY2023", "FY2024", cutoff))


def test_independently_specified_invalid_fiscal_years_and_order_are_rejected():
    cases = (
        ("2023", "FY2024"),
        ("FY20a3", "FY2024"),
        ("FY２０２３", "FY2024"),
        ("FY2023", "FY24"),
        ("FY2024", "FY2024"),
        ("FY2025", "FY2024"),
    )
    for earlier, later in cases:
        rejected(CalculateGrowthInput("Northstar Analytics", earlier, later, "2025-05-01"))


def test_independently_specified_real_leap_date_remains_supported():
    given = CalculateGrowthInput("Northstar Analytics", "FY2023", "FY2024", "2024-02-29")
    made = CalculateGrowthOutput(GrowthStatus.MISSING_EVIDENCE, "", "", "", "", "", "")
    assert verifier.verify_task("calculate-growth", given, made, None, ".")["valid"] is True
