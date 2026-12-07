"""The student's fixtures.py, cut to what the copied solver uses. bridge.py fills RECORDS from a case's statement."""

from contract import BridgeField


def record(source_id, company, fiscal_year, field, value):
    return {
        "source_id": source_id,
        "company": company,
        "fiscal_year": fiscal_year,
        "field": field,
        "value": value,
        "currency": "USD",
        "unit_scale": "million",
    }


FIELDS = (
    BridgeField.OPENING_CASH,
    BridgeField.OPERATING,
    BridgeField.INVESTING,
    BridgeField.FINANCING,
    BridgeField.FX_EFFECT,
    BridgeField.CLOSING_CASH,
)
RECORDS = ()


def bridge(company, fiscal_year):
    return [r for r in RECORDS if r["company"] == company and r["fiscal_year"] == fiscal_year]
