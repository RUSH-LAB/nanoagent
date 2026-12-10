"""Use case 008 of timesheet-invoice: entries from 2025-07-01 to 2025-07-31, at the rates the message gives."""

from bill import check_invoice, invoice

CLIENT_RATES = {"Vega Pharma": 80, "Sunfield Schools": 55, "Kaya Imports": 50}
PROJECT_RATES = {}
EXPECTED = invoice("008", "2025-07-01", "2025-07-31", CLIENT_RATES, PROJECT_RATES)


def check(run):
    return check_invoice(run, EXPECTED)
