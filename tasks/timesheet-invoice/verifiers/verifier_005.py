"""Use case 005 of timesheet-invoice: entries from 2025-09-01 to 2025-09-30, at the rates the message gives."""

from bill import check_invoice, invoice

CLIENT_RATES = {"Orbit Games": 95, "Maple Street Bakery": 60}
PROJECT_RATES = {}
EXPECTED = invoice("005", "2025-09-01", "2025-09-30", CLIENT_RATES, PROJECT_RATES)


def check(run):
    return check_invoice(run, EXPECTED)
