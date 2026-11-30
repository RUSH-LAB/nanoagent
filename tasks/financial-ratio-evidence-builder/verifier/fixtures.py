"""Authoritative fictional financial-statement facts."""


def fact(source_id, company, fiscal_year, metric, period_basis, value, currency, unit_scale):
    return {
        "source_id": source_id,
        "company": company,
        "fiscal_year": fiscal_year,
        "metric": metric,
        "period_basis": period_basis,
        "value": value,
        "currency": currency,
        "unit_scale": unit_scale,
    }


COMPANIES = ("Aquila Stores", "Birch Works", "Cobalt Medical", "Dune Systems")
RECORDS = (
    fact("AS23-TA", COMPANIES[0], "FY2023", "Total assets", "year-end instant", "400", "USD", "million"),
    fact("AS24-CA", COMPANIES[0], "FY2024", "Current assets", "year-end instant", "200.00", "USD", "million"),
    fact("AS24-CL", COMPANIES[0], "FY2024", "Current liabilities", "year-end instant", "100000", "USD", "thousand"),
    fact("AS24-NI", COMPANIES[0], "FY2024", "Net income", "full fiscal year", "-20", "USD", "million"),
    fact("AS24-TA", COMPANIES[0], "FY2024", "Total assets", "year-end instant", "600", "USD", "million"),
    fact("BW23-TA", COMPANIES[1], "FY2023", "Total assets", "year-end instant", "300", "EUR", "million"),
    fact("BW24-CA", COMPANIES[1], "FY2024", "Current assets", "year-end instant", "150", "EUR", "million"),
    fact("BW24-CL", COMPANIES[1], "FY2024", "Current liabilities", "year-end instant", "0", "EUR", "million"),
    fact("BW24-NI", COMPANIES[1], "FY2024", "Net income", "full fiscal year", "30000", "EUR", "thousand"),
    fact("BW24-TA", COMPANIES[1], "FY2024", "Total assets", "year-end instant", "300", "EUR", "million"),
    fact("CM23-TA", COMPANIES[2], "FY2023", "Total assets", "year-end instant", "100", "USD", "million"),
    fact("CM24-CA", COMPANIES[2], "FY2024", "Current assets", "year-end instant", "50", "USD", "million"),
    fact("CM24-CL", COMPANIES[2], "FY2024", "Current liabilities", "year-end instant", "25", "USD", "million"),
    fact("CM24-TA", COMPANIES[2], "FY2024", "Total assets", "year-end instant", "120", "USD", "million"),
    fact("DS23-TA", COMPANIES[3], "FY2023", "Total assets", "year-end instant", "-100", "USD", "million"),
    fact("DS24-NI", COMPANIES[3], "FY2024", "Net income", "full fiscal year", "10", "USD", "million"),
    fact("DS24-TA", COMPANIES[3], "FY2024", "Total assets", "year-end instant", "50", "USD", "million"),
)
SCALES = {"units": "1", "thousand": "1000", "million": "1000000"}


def record_by_source(source_id):
    for item in RECORDS:
        if item["source_id"] == source_id:
            return item
    return None


def find(company, fiscal_year, metric):
    for item in RECORDS:
        if item["company"] == company and item["fiscal_year"] == fiscal_year and item["metric"] == metric:
            return item
    return None


def excerpt(item):
    return (
        "SYNTHETIC FINANCIAL FACT — fictional, not a real filing.\n"
        f"Source ID: {item['source_id']}\nCompany: {item['company']}\nFiscal year: {item['fiscal_year']}\n"
        f"Period basis: {item['period_basis']}\n{item['metric']}: {item['value']} {item['currency']} {item['unit_scale']}\nCitation: {item['source_id']}"
    )
