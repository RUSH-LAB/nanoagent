"""Use case 001 of wa-saam-travel-versioned-audit: what the voucher reimburses."""

from voucher import answer, check_answer

# The voucher facts the prompt states, in the student's fields (money in cents, dates YYYY-MM-DD).
VOUCHER = {
    "departure_date": "2024-12-31",
    "return_date": "2025-01-05",
    "overnight": True,
    "travel_status_minutes": None,
    "air": {
        "origin": "SEA",
        "destination": "NRT",
        "segments": [
            {
                "flight": "CP 51",
                "origin": "SEA",
                "destination": "NRT",
                "depart_local": "2024-12-31T12:40",
                "arrive_local": "2025-01-01T15:40",
                "in_air_minutes": 600
            }
        ],
        "scheduled_one_way_minutes": 600,
        "cabin_flown": "business",
        "booking_date": "2024-11-20",
        "business_approval_date": "2024-11-22",
        "unused_state_miles": 0
    },
    "pov_drives": [],
    "lodging": None
}
EXPECTED = answer(VOUCHER, 'employee')


def check(run):
    return check_answer(run, EXPECTED)
