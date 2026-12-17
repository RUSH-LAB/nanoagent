"""Use case 002 of timesheet-invoice: entries from 2025-11-01 to 2025-11-30, at the rates the message gives."""

from bill import check_invoice, invoice

CLIENT_RATES = {"Cobalt Logistics": 140, "Pine & Pixel": 110}
PROJECT_RATES = {}
EXPECTED = invoice("002", "2025-11-01", "2025-11-30", CLIENT_RATES, PROJECT_RATES)


def check(run):
    return check_invoice(run, EXPECTED)
