import pytest
from slimconfig import build_output

import verifier
from contract import (
    CalculateGrowthInput,
    CalculateGrowthOutput,
    GrowthStatus,
    ListRevenueFilingsInput,
    ReadRevenueFilingInput,
)
from plugin import list_revenue_filings, read_revenue_filing


def check(company, cutoff, output, earlier="FY2023", later="FY2024"):
    args = CalculateGrowthInput(company, earlier, later, cutoff)
    return verifier.verify_task("calculate-growth", args, output, None, ".")


def output(status, first="", second="", first_value="", second_value="", currency="", growth=""):
    return CalculateGrowthOutput(status, first, second, first_value, second_value, currency, growth)


def test_amendment_cutoff_and_scale_normalization():
    before = output(GrowthStatus.CALCULATED, "NA23-ORIG", "NA24-ORIG", "100000000.00", "132000000.00", "USD", "32.00")
    after = output(GrowthStatus.CALCULATED, "NA23-AMEND", "NA24-ORIG", "110000000", "132000000.00", "USD", "20.00")
    latest = output(GrowthStatus.CALCULATED, "NA23-AMEND", "NA24-AMEND", "110000000", "121000000.00", "USD", "10.00")
    assert check("Northstar Analytics", "2025-03-01", before)["valid"] is True
    assert check("Northstar Analytics", "2025-05-01", after)["valid"] is True
    assert check("Northstar Analytics", "2025-07-01", latest)["valid"] is True


def test_decline_zero_negative_and_missing():
    decline = output(GrowthStatus.CALCULATED, "HT23-ORIG", "HT24-ORIG", "200000000", "150000000", "EUR", "-25.00")
    zero = output(GrowthStatus.UNDEFINED_BASE, "LT23-ORIG", "LT24-ORIG", "0", "50000000", "USD", "")
    negative = output(GrowthStatus.UNDEFINED_BASE, "MB23-ORIG", "MB24-ORIG", "-5000000.0", "10000000.0", "USD", "")
    missing = output(GrowthStatus.MISSING_EVIDENCE)
    assert check("Harbor Textiles", "2025-04-01", decline)["valid"] is True
    assert check("Lumen Transit", "2025-04-01", zero)["valid"] is True
    assert check("Meridian Bio", "2025-05-01", negative)["valid"] is True
    assert check("Harbor Textiles", "2024-12-31", missing)["valid"] is True


def test_wrong_selection_value_and_missing_submission_rejected():
    wrong = output(GrowthStatus.CALCULATED, "NA23-ORIG", "NA24-ORIG", "100000000.00", "132000000.00", "USD", "32.00")
    assert check("Northstar Analytics", "2025-05-01", wrong)["valid"] is False
    assert check("Northstar Analytics", "2025-05-01", None)["valid"] is False


def test_malformed_date_and_output_rejected():
    assert check("Northstar Analytics", "03/01/2025", output(GrowthStatus.MISSING_EVIDENCE))["valid"] is False
    with pytest.raises(ValueError, match="missing field"):
        build_output({"status": "calculated"}, CalculateGrowthOutput)
    with pytest.raises(ValueError, match="not a valid GrowthStatus"):
        build_output(
            {
                "status": "wrong",
                "earlier_source_id": "",
                "later_source_id": "",
                "earlier_value": "",
                "later_value": "",
                "currency": "",
                "growth_percent": "",
            },
            CalculateGrowthOutput,
        )


def test_tools_return_complete_evidence_and_reject_unknowns():
    given = ListRevenueFilingsInput("Northstar Analytics")
    listed = list_revenue_filings(given)
    assert len(listed.filings) == 4
    assert verifier.verify_output("list_revenue_filings", given, listed, ".")["valid"] is True
    read_given = ReadRevenueFilingInput("NA23-AMEND")
    read = read_revenue_filing(read_given)
    assert "110000 USD thousand" in read.excerpt
    assert verifier.verify_output("read_revenue_filing", read_given, read, ".")["valid"] is True
    with pytest.raises(ValueError, match="unknown source_id"):
        read_revenue_filing(ReadRevenueFilingInput("NOPE"))


def test_fixture_selection_is_unique_and_verdict_deterministic():
    from verifier.fixtures import RECORDS

    ids = [r["source_id"] for r in RECORDS]
    publications = [(r["company"], r["fiscal_year"], r["published_date"]) for r in RECORDS]
    assert len(RECORDS) == 10 and len(ids) == len(set(ids)) and len(publications) == len(set(publications))
    answer = output(GrowthStatus.CALCULATED, "HT23-ORIG", "HT24-ORIG", "200000000", "150000000", "EUR", "-25.00")
    assert check("Harbor Textiles", "2025-04-01", answer) == check("Harbor Textiles", "2025-04-01", answer)
