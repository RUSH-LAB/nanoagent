from contract import CashRecordMetadata, ListCashRecordsOutput, ReadCashRecordOutput
from verifier.fixtures import COMPANIES, RECORDS, excerpt, record_by_source


def list_cash_records(given):
    if given.company and given.company not in COMPANIES:
        raise ValueError("unknown company")
    rows = RECORDS if not given.company else tuple(r for r in RECORDS if r["company"] == given.company)
    return ListCashRecordsOutput(
        [
            CashRecordMetadata(
                r["source_id"], r["company"], r["fiscal_year"], r["field"], r["currency"], r["unit_scale"]
            )
            for r in rows
        ]
    )


def read_cash_record(given):
    row = record_by_source(given.source_id)
    if row is None:
        raise ValueError(f"unknown source_id: {given.source_id}")
    return ReadCashRecordOutput(given.source_id, excerpt(row))
