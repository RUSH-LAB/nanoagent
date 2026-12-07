"""Use case 003 of blackbaud-flight-policy: business to Honolulu with the VP's sign-off, but the trip is domestic."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Simone Achebe',
    'traveller_title': 'Director, Customer Advocacy',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'home_country': 'US',
    'on_leadership_team': False,
    'origin': 'BOS',
    'destination': 'HNL',
    'travel_date': dated('+29d>work'),
    'return_date': '',
    'booking_date': dated('+0d'),
    'purpose': 'Customer conference in Honolulu',
    'purpose_kind': 'CONFERENCE',
    'medical_need_on_file': False,
    'sign_offs': [{'role': 'VICE_PRESIDENT', 'name': 'Paul Brennan', 'subject': 'BUSINESS_CLASS'}],
    'colleagues_on_flights': [],
    'tickets_held': [],
    'driving_minutes': 0,
    'requested_cabin': 'BUSINESS',
    'wants_upgradeable_fare': False,
    'loyalty_airline': '',
}
EXPECTED, ACCEPTED = decide("003", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
