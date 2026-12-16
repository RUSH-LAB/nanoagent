"""Use case 004 of timesheet-invoice: entries from 2025-11-01 to 2025-11-30, at the rates the message gives."""

from bill import check_invoice, invoice

CLIENT_RATES = {"Brightwater Clinic": 150, "Kestrel Foods": 135}
PROJECT_RATES = {"Staff training": 95}
EXPECTED = invoice("004", "2025-11-01", "2025-11-30", CLIENT_RATES, PROJECT_RATES)


def check(run):
    return check_invoice(run, EXPECTED)
