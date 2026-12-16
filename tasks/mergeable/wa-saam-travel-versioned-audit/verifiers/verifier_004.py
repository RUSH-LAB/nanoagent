"""Use case 004 of wa-saam-travel-versioned-audit: what the voucher reimburses."""

from voucher import answer, check_answer

# The voucher facts the prompt states, in the student's fields (money in cents, dates YYYY-MM-DD).
VOUCHER = {
    "departure_date": "2025-12-31",
    "return_date": "2026-01-01",
    "overnight": True,
    "travel_status_minutes": None,
    "air": None,
    "pov_drives": [
        {
            "date": "2025-12-31",
            "from_place": "Olympia",
            "to_place": "Spokane",
            "miles": 321
        },
        {
            "date": "2026-01-01",
            "from_place": "Spokane",
            "to_place": "Olympia",
            "miles": 321
        }
    ],
    "lodging": None
}
EXPECTED = answer(VOUCHER, 'employee')


def check(run):
    return check_answer(run, EXPECTED)
