"""Use case 006 of timesheet-invoice: entries from 2025-11-01 to 2025-11-30, at the rates the message gives."""

from bill import check_invoice, invoice

CLIENT_RATES = {"Riverside Library": 90, "Cascade Outdoor": 110}
PROJECT_RATES = {"Retainer": 80}
EXPECTED = invoice("006", "2025-11-01", "2025-11-30", CLIENT_RATES, PROJECT_RATES)


def check(run):
    return check_invoice(run, EXPECTED)
