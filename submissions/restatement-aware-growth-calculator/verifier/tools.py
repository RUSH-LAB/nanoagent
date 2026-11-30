from contract import RevenueMetadata

from .checks import result
from .fixtures import COMPANIES, RECORDS, excerpt, record_by_source


def metadata(item):
    return RevenueMetadata(
        **{
            k: item[k]
            for k in ("source_id", "company", "fiscal_year", "published_date", "filing_kind", "currency", "unit_scale")
        }
    )


def verify_list_input(value):
    return result(
        not value.company or value.company in COMPANIES,
        "input is valid" if not value.company or value.company in COMPANIES else "unknown company",
    )


def verify_list_output(given, made, workspace):
    records = RECORDS if not given.company else tuple(r for r in RECORDS if r["company"] == given.company)
    valid = made.filings == [metadata(r) for r in records]
    return result(valid, "filing metadata is complete" if valid else "filing metadata is incomplete or changed")


def verify_read_input(value):
    valid = record_by_source(value.source_id) is not None
    return result(valid, "input is valid" if valid else "unknown source_id")


def verify_read_output(given, made, workspace):
    item = record_by_source(given.source_id)
    valid = item is not None and made.source_id == given.source_id and made.excerpt == excerpt(item)
    return result(valid, "excerpt is authoritative" if valid else "excerpt or citation is incorrect")
