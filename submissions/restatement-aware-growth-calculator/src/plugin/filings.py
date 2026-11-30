from contract import ListRevenueFilingsOutput, ReadRevenueFilingOutput, RevenueMetadata
from verifier.fixtures import COMPANIES, RECORDS, excerpt, record_by_source


def list_revenue_filings(given):
    if given.company and given.company not in COMPANIES:
        raise ValueError("company must be empty or an exact fictional company name")
    records = RECORDS if not given.company else tuple(r for r in RECORDS if r["company"] == given.company)
    return ListRevenueFilingsOutput(
        filings=[
            RevenueMetadata(
                **{
                    k: r[k]
                    for k in (
                        "source_id",
                        "company",
                        "fiscal_year",
                        "published_date",
                        "filing_kind",
                        "currency",
                        "unit_scale",
                    )
                }
            )
            for r in records
        ]
    )


def read_revenue_filing(given):
    record = record_by_source(given.source_id)
    if record is None:
        raise ValueError(f"unknown source_id: {given.source_id}")
    return ReadRevenueFilingOutput(source_id=given.source_id, excerpt=excerpt(record))
