"""Use case 001 of timesheet-invoice: entries from 2025-10-01 to 2025-10-31, at the rates the message gives."""

from bill import check_invoice, invoice

CLIENT_RATES = {"Fernhill Coffee": 85, "Harbor Yoga": 75, "Lumen Books": 90}
PROJECT_RATES = {}
EXPECTED = invoice("001", "2025-10-01", "2025-10-31", CLIENT_RATES, PROJECT_RATES)


def check(run):
    return check_invoice(run, EXPECTED)
