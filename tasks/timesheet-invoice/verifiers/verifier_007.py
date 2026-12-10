"""Use case 007 of timesheet-invoice: entries from 2025-10-01 to 2025-10-31, at the rates the message gives."""

from bill import check_invoice, invoice

CLIENT_RATES = {"Dr. Alvarez Family Practice": 85, "Hollis & Grant LLP": 105}
PROJECT_RATES = {}
EXPECTED = invoice("007", "2025-10-01", "2025-10-31", CLIENT_RATES, PROJECT_RATES)


def check(run):
    return check_invoice(run, EXPECTED)
