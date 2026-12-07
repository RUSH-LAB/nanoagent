"""Use case 001 of blackbaud-flight-policy: a domestic trip where the cheapest seat is a refundable fare."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Kevin Duarte',
    'traveller_title': 'Customer Marketing Manager',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'home_country': 'US',
    'on_leadership_team': False,
    'origin': 'ORD',
    'destination': 'LAX',
    'travel_date': '2027-01-14',
    'return_date': '',
    'booking_date': '2026-12-17',
    'purpose': 'Nonprofit customer conference in Los Angeles',
    'purpose_kind': 'CONFERENCE',
    'medical_need_on_file': False,
    'sign_offs': [],
    'colleagues_on_flights': [],
    'tickets_held': [],
    'driving_minutes': 0,
    'requested_cabin': 'ECONOMY',
    'wants_upgradeable_fare': False,
    'loyalty_airline': '',
}
EXPECTED, ACCEPTED = decide("001", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
