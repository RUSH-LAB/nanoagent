from contract import FactMetadata, ListFinancialFactsOutput, ReadFinancialFactOutput
from verifier.fixtures import COMPANIES, RECORDS, excerpt, record_by_source

FIELDS = ("source_id", "company", "fiscal_year", "metric", "period_basis", "currency", "unit_scale")


def list_financial_facts(given):
    if given.company and given.company not in COMPANIES:
        raise ValueError("unknown company")
    records = RECORDS if not given.company else tuple(r for r in RECORDS if r["company"] == given.company)
    return ListFinancialFactsOutput(facts=[FactMetadata(**{k: r[k] for k in FIELDS}) for r in records])


def read_financial_fact(given):
    item = record_by_source(given.source_id)
    if item is None:
        raise ValueError(f"unknown source_id: {given.source_id}")
    return ReadFinancialFactOutput(given.source_id, excerpt(item))
