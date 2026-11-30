import verifier
from contract import CalculateRatioInput, CalculateRatioOutput, Ratio, RatioComponent, RatioStatus


def test_independent_expected_example():
    given = CalculateRatioInput("Aquila Stores", "FY2024", Ratio.CURRENT_RATIO)
    parts = [
        RatioComponent("Current assets", "FY2024", "AS24-CA", "200000000.00", "USD"),
        RatioComponent("Current liabilities", "FY2024", "AS24-CL", "100000000", "USD"),
    ]
    assert (
        verifier.verify_task(
            "calculate-ratio", given, CalculateRatioOutput(RatioStatus.CALCULATED, parts, "2.00"), None, "."
        )["valid"]
        is True
    )
