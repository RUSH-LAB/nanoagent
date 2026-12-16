"""Use case 005 of wa-saam-travel-versioned-audit: what the voucher reimburses."""

from voucher import answer, check_answer

# The voucher facts the prompt states, in the student's fields (money in cents, dates YYYY-MM-DD).
VOUCHER = {
    "departure_date": "2024-12-31",
    "return_date": "2024-12-31",
    "overnight": False,
    "travel_status_minutes": 300,
    "air": None,
    "pov_drives": [
        {
            "date": "2024-12-31",
            "from_place": "Shelton",
            "to_place": "Millersylvania State Park and back",
            "miles": 87
        }
    ],
    "lodging": None
}
EXPECTED = answer(VOUCHER, 'volunteer')


def check(run):
    return check_answer(run, EXPECTED)
