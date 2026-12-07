"""Use case 005 of blackbaud-flight-policy: a backup ticket for a trip the traveller is already ticketed on."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Brian Castellano',
    'traveller_title': 'Regional Sales Manager',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'home_country': 'US',
    'on_leadership_team': False,
    'origin': 'AUS',
    'destination': 'ORD',
    'travel_date': dated('+23d>work'),
    'return_date': '',
    'booking_date': dated('+0d'),
    'purpose': 'Customer visit in Chicago',
    'purpose_kind': 'CUSTOMER_VISIT',
    'medical_need_on_file': False,
    'sign_offs': [],
    'colleagues_on_flights': [],
    'tickets_held': [{'flight_number': 'UA 1983', 'date': dated('+23d>work'), 'origin': 'AUS', 'destination': 'ORD'}],
    'driving_minutes': 0,
    'requested_cabin': 'ECONOMY',
    'wants_upgradeable_fare': False,
    'loyalty_airline': '',
}
EXPECTED, ACCEPTED = decide("005", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
