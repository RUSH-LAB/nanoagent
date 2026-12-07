"""Use case 002 of wa-saam-travel-versioned-audit: what the voucher reimburses."""

from voucher import answer, check_answer

# The voucher facts the prompt states, in the student's fields (money in cents, dates YYYY-MM-DD).
VOUCHER = {
    "departure_date": "2026-10-18",
    "return_date": "2026-10-22",
    "overnight": True,
    "travel_status_minutes": None,
    "air": {
        "origin": "SEA",
        "destination": "ORD",
        "segments": [
            {
                "flight": "SA 128",
                "origin": "SEA",
                "destination": "ORD",
                "depart_local": "2026-10-18T09:00",
                "arrive_local": "2026-10-18T15:05",
                "in_air_minutes": 245
            }
        ],
        "scheduled_one_way_minutes": 245,
        "cabin_flown": "business",
        "booking_date": "2026-09-10",
        "business_approval_date": None,
        "unused_state_miles": 0
    },
    "pov_drives": [
        {
            "date": "2026-10-18",
            "from_place": "Olympia",
            "to_place": "Sea-Tac Airport",
            "miles": 61
        },
        {
            "date": "2026-10-22",
            "from_place": "Sea-Tac Airport",
            "to_place": "Olympia",
            "miles": 61
        }
    ],
    "lodging": {
        "location": "Chicago",
        "hotel": "Lakeshore Grand Hotel",
        "nights": 4,
        "nightly_rate_cents": 41000,
        "max_lodging_cents": 23200,
        "mie_cents": 9200,
        "exception_approval_date": "2026-09-28",
        "claimed_reasons": [
            "conference_venue"
        ],
        "attendance_required": False,
        "lowest_advertised_rate_cents": None
    }
}
EXPECTED = answer(VOUCHER, 'employee')


def check(run):
    return check_answer(run, EXPECTED)
