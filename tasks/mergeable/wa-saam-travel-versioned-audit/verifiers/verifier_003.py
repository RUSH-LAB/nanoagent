"""Use case 003 of wa-saam-travel-versioned-audit: what the voucher reimburses."""

from voucher import answer, check_answer

# The voucher facts the prompt states, in the student's fields (money in cents, dates YYYY-MM-DD).
VOUCHER = {
    "departure_date": "2026-10-12",
    "return_date": "2026-10-15",
    "overnight": True,
    "travel_status_minutes": None,
    "air": None,
    "pov_drives": [],
    "lodging": {
        "location": "Boston",
        "hotel": "Boston Marriott Copley Place",
        "nights": 3,
        "nightly_rate_cents": 72000,
        "max_lodging_cents": 36500,
        "mie_cents": 9200,
        "exception_approval_date": "2026-09-15",
        "claimed_reasons": [
            "conference_venue"
        ],
        "attendance_required": True,
        "lowest_advertised_rate_cents": 70500
    }
}
EXPECTED = answer(VOUCHER, 'employee')


def check(run):
    return check_answer(run, EXPECTED)
