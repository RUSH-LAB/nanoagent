import pytest
from slimconfig import build_output

import verifier
from contract import (
    CalculateRatioInput,
    CalculateRatioOutput,
    ListFinancialFactsInput,
    Ratio,
    RatioComponent,
    RatioStatus,
    ReadFinancialFactInput,
)
from plugin import list_financial_facts, read_financial_fact


def comp(metric, year, source, value, currency="USD"):
    return RatioComponent(metric, year, source, value, currency)


def check(company, ratio, output, year="FY2024"):
    return verifier.verify_task("calculate-ratio", CalculateRatioInput(company, year, ratio), output, None, ".")


def test_current_ratio_with_scale_normalization():
    parts = [
        comp("Current assets", "FY2024", "AS24-CA", "200000000.00"),
        comp("Current liabilities", "FY2024", "AS24-CL", "100000000"),
    ]
    assert (
        check("Aquila Stores", Ratio.CURRENT_RATIO, CalculateRatioOutput(RatioStatus.CALCULATED, parts, "2.00"))[
            "valid"
        ]
        is True
    )


def test_roa_uses_opening_assets_and_allows_negative_income():
    parts = [
        comp("Net income", "FY2024", "AS24-NI", "-20000000"),
        comp("Total assets", "FY2023", "AS23-TA", "400000000"),
        comp("Total assets", "FY2024", "AS24-TA", "600000000"),
    ]
    assert (
        check("Aquila Stores", Ratio.RETURN_ON_ASSETS, CalculateRatioOutput(RatioStatus.CALCULATED, parts, "-4.00"))[
            "valid"
        ]
        is True
    )


def test_zero_and_negative_denominators_are_undefined():
    current = [
        comp("Current assets", "FY2024", "BW24-CA", "150000000", "EUR"),
        comp("Current liabilities", "FY2024", "BW24-CL", "0", "EUR"),
    ]
    assert (
        check("Birch Works", Ratio.CURRENT_RATIO, CalculateRatioOutput(RatioStatus.UNDEFINED_DENOMINATOR, current, ""))[
            "valid"
        ]
        is True
    )
    roa = [
        comp("Net income", "FY2024", "DS24-NI", "10000000"),
        comp("Total assets", "FY2023", "DS23-TA", "-100000000"),
        comp("Total assets", "FY2024", "DS24-TA", "50000000"),
    ]
    assert (
        check("Dune Systems", Ratio.RETURN_ON_ASSETS, CalculateRatioOutput(RatioStatus.UNDEFINED_DENOMINATOR, roa, ""))[
            "valid"
        ]
        is True
    )


def test_missing_wrong_citation_and_missing_submission_rejected():
    missing = CalculateRatioOutput(RatioStatus.MISSING_COMPONENTS, [], "")
    assert check("Cobalt Medical", Ratio.RETURN_ON_ASSETS, missing)["valid"] is True
    wrong = [
        comp("Current assets", "FY2024", "CM24-CA", "50000000"),
        comp("Current liabilities", "FY2024", "AS24-CL", "25000000"),
    ]
    assert (
        check("Cobalt Medical", Ratio.CURRENT_RATIO, CalculateRatioOutput(RatioStatus.CALCULATED, wrong, "2.00"))[
            "valid"
        ]
        is False
    )
    assert check("Cobalt Medical", Ratio.CURRENT_RATIO, None)["valid"] is False


def test_malformed_contract_and_year_rejected():
    with pytest.raises(ValueError, match="not a valid Ratio"):
        build_output({"company": "Aquila Stores", "fiscal_year": "FY2024", "ratio": "quick_ratio"}, CalculateRatioInput)
    assert (
        verifier.verify_task(
            "calculate-ratio",
            CalculateRatioInput("Aquila Stores", "2024", Ratio.CURRENT_RATIO),
            CalculateRatioOutput(RatioStatus.MISSING_COMPONENTS, [], ""),
            None,
            ".",
        )["valid"]
        is False
    )


def test_tools_and_fixture_uniqueness():
    given = ListFinancialFactsInput("Aquila Stores")
    listed = list_financial_facts(given)
    assert (
        len(listed.facts) == 5 and verifier.verify_output("list_financial_facts", given, listed, ".")["valid"] is True
    )
    read_given = ReadFinancialFactInput("AS24-NI")
    read = read_financial_fact(read_given)
    assert (
        "-20 USD million" in read.excerpt
        and verifier.verify_output("read_financial_fact", read_given, read, ".")["valid"] is True
    )
    with pytest.raises(ValueError, match="unknown source_id"):
        read_financial_fact(ReadFinancialFactInput("NOPE"))
    from verifier.fixtures import RECORDS

    keys = [(r["company"], r["fiscal_year"], r["metric"]) for r in RECORDS]
    assert len(RECORDS) == 17 and len(keys) == len(set(keys))


def test_deterministic_verdict():
    answer = CalculateRatioOutput(RatioStatus.MISSING_COMPONENTS, [], "")
    assert check("Cobalt Medical", Ratio.RETURN_ON_ASSETS, answer) == check(
        "Cobalt Medical", Ratio.RETURN_ON_ASSETS, answer
    )
