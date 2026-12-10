"""Use case 009 of timesheet-invoice: entries from 2025-08-18 to 2025-09-05, at the rates the message gives."""

from bill import check_invoice, invoice

CLIENT_RATES = {"Meridian Health": 125, "Tidewater Credit Union": 140}
PROJECT_RATES = {}
EXPECTED = invoice("009", "2025-08-18", "2025-09-05", CLIENT_RATES, PROJECT_RATES)


def check(run):
    return check_invoice(run, EXPECTED)
