"""Use case 010 of timesheet-invoice: entries from 2025-12-01 to 2025-12-07, at the rates the message gives."""

from bill import check_invoice, invoice

CLIENT_RATES = {"Copperline Brewing": 100, "Wildflower Florist": 85}
PROJECT_RATES = {"Hosting & care": 60}
EXPECTED = invoice("010", "2025-12-01", "2025-12-07", CLIENT_RATES, PROJECT_RATES)


def check(run):
    return check_invoice(run, EXPECTED)
