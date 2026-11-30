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


COMPANIES = ("Aurora Media", "Beacon Labs", "Cedar Shipping", "Delta Arts")
FIELDS = (
    BridgeField.OPENING_CASH,
    BridgeField.OPERATING,
    BridgeField.INVESTING,
    BridgeField.FINANCING,
    BridgeField.FX_EFFECT,
    BridgeField.CLOSING_CASH,
)
RECORDS = (
    record("AM24-OPEN", COMPANIES[0], "FY2024", FIELDS[0], "100"),
    record("AM24-OP", COMPANIES[0], "FY2024", FIELDS[1], "50"),
    record("AM24-INV", COMPANIES[0], "FY2024", FIELDS[2], "-20"),
    record("AM24-FIN", COMPANIES[0], "FY2024", FIELDS[3], "10"),
    record("AM24-FX", COMPANIES[0], "FY2024", FIELDS[4], "-5"),
    record("AM24-CLOSE", COMPANIES[0], "FY2024", FIELDS[5], "135"),
    record("BL24-OPEN", COMPANIES[1], "FY2024", FIELDS[0], "0"),
    record("BL24-OP", COMPANIES[1], "FY2024", FIELDS[1], "-10"),
    record("BL24-INV", COMPANIES[1], "FY2024", FIELDS[2], "-20"),
    record("BL24-FIN", COMPANIES[1], "FY2024", FIELDS[3], "50"),
    record("BL24-FX", COMPANIES[1], "FY2024", FIELDS[4], "0"),
    record("BL24-CLOSE", COMPANIES[1], "FY2024", FIELDS[5], "20"),
    record("CS24-OPEN", COMPANIES[2], "FY2024", FIELDS[0], "200"),
    record("CS24-OP", COMPANIES[2], "FY2024", FIELDS[1], "30"),
    record("CS24-INV", COMPANIES[2], "FY2024", FIELDS[2], "-40"),
    record("CS24-FIN", COMPANIES[2], "FY2024", FIELDS[3], "-10"),
    record("CS24-FX", COMPANIES[2], "FY2024", FIELDS[4], "5"),
    record("CS24-CLOSE", COMPANIES[2], "FY2024", FIELDS[5], "185"),
    record("DA24-OPEN", COMPANIES[3], "FY2024", FIELDS[0], "50"),
    record("DA24-OP", COMPANIES[3], "FY2024", FIELDS[1], "0"),
    record("DA24-INV", COMPANIES[3], "FY2024", FIELDS[2], "0"),
    record("DA24-FIN", COMPANIES[3], "FY2024", FIELDS[3], "0"),
    record("DA24-FX", COMPANIES[3], "FY2024", FIELDS[4], "0"),
    record("DA24-CLOSE", COMPANIES[3], "FY2024", FIELDS[5], "50"),
)


def record_by_source(source_id):
    for row in RECORDS:
        if row["source_id"] == source_id:
            return row
    return None


def bridge(company, fiscal_year):
    return [r for r in RECORDS if r["company"] == company and r["fiscal_year"] == fiscal_year]


def excerpt(row):
    return (
        "SYNTHETIC CASH-FLOW RECORD — fictional, not a real filing or payment record.\n"
        f"Source ID: {row['source_id']}\nCompany: {row['company']}\nFiscal year: {row['fiscal_year']}\nField: {row['field'].value}\nAmount: {row['value']} USD million\nCitation: {row['source_id']}"
    )
