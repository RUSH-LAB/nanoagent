"""Authoritative fictional annual revenue records."""


def record(source_id, company, fiscal_year, published_date, filing_kind, value, currency, unit_scale):
    return {
        "source_id": source_id,
        "company": company,
        "fiscal_year": fiscal_year,
        "published_date": published_date,
        "filing_kind": filing_kind,
        "value": value,
        "currency": currency,
        "unit_scale": unit_scale,
    }


COMPANIES = ("Northstar Analytics", "Harbor Textiles", "Lumen Transit", "Meridian Bio")
RECORDS = (
    record("NA23-ORIG", COMPANIES[0], "FY2023", "2024-02-15", "original", "100.00", "USD", "million"),
    record("NA23-AMEND", COMPANIES[0], "FY2023", "2025-04-01", "amended", "110000", "USD", "thousand"),
    record("NA24-ORIG", COMPANIES[0], "FY2024", "2025-02-20", "original", "132.00", "USD", "million"),
    record("NA24-AMEND", COMPANIES[0], "FY2024", "2025-06-15", "amended", "121.00", "USD", "million"),
    record("HT23-ORIG", COMPANIES[1], "FY2023", "2024-03-01", "original", "200", "EUR", "million"),
    record("HT24-ORIG", COMPANIES[1], "FY2024", "2025-03-01", "original", "150000", "EUR", "thousand"),
    record("LT23-ORIG", COMPANIES[2], "FY2023", "2024-01-31", "original", "0", "USD", "million"),
    record("LT24-ORIG", COMPANIES[2], "FY2024", "2025-01-31", "original", "50", "USD", "million"),
    record("MB23-ORIG", COMPANIES[3], "FY2023", "2024-04-10", "original", "-5.0", "USD", "million"),
    record("MB24-ORIG", COMPANIES[3], "FY2024", "2025-04-10", "original", "10.0", "USD", "million"),
)
SCALES = {"units": "1", "thousand": "1000", "million": "1000000"}


def record_by_source(source_id):
    for item in RECORDS:
        if item["source_id"] == source_id:
            return item
    return None


def select(company, fiscal_year, as_of_date):
    candidates = [
        r
        for r in RECORDS
        if r["company"] == company and r["fiscal_year"] == fiscal_year and r["published_date"] <= as_of_date
    ]
    return max(candidates, key=lambda r: r["published_date"]) if candidates else None


def excerpt(item):
    return (
        "SYNTHETIC ANNUAL REVENUE FILING — fictional, not a real filing.\n"
        f"Source ID: {item['source_id']}\nCompany: {item['company']}\nFiscal year: {item['fiscal_year']}\n"
        f"Published: {item['published_date']}\nFiling kind: {item['filing_kind']}\n"
        f"Annual revenue: {item['value']} {item['currency']} {item['unit_scale']}\nCitation: {item['source_id']}"
    )
