"""Use case 002 of blackbaud-flight-policy: a leadership-team member whose cheapest flight already carries three of the team."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Thomas Reyes',
    'traveller_title': 'Chief Revenue Officer',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'home_country': 'US',
    'on_leadership_team': True,
    'origin': 'AUS',
    'destination': 'BOS',
    'travel_date': dated('+35d>work'),
    'return_date': '',
    'booking_date': dated('+0d'),
    'purpose': 'Leadership offsite at the Cambridge office',
    'purpose_kind': 'INTERNAL_MEETING',
    'medical_need_on_file': False,
    'sign_offs': [],
    'colleagues_on_flights': [{'name': 'Sandra Kim', 'title': 'Chief Financial Officer', 'on_leadership_team': True, 'flight_number': 'B6 1540', 'date': dated('+35d>work')}, {'name': 'Victor Hale', 'title': 'Chief Technology Officer', 'on_leadership_team': True, 'flight_number': 'B6 1540', 'date': dated('+35d>work')}, {'name': 'Nora Patel', 'title': 'Chief People Officer', 'on_leadership_team': True, 'flight_number': 'B6 1540', 'date': dated('+35d>work')}],
    'tickets_held': [],
    'driving_minutes': 0,
    'requested_cabin': 'ECONOMY',
    'wants_upgradeable_fare': False,
    'loyalty_airline': '',
}
EXPECTED, ACCEPTED = decide("002", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
