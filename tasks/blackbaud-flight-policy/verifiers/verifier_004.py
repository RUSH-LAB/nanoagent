"""Use case 004 of blackbaud-flight-policy: business to Bogota with the VP's sign-off; the trip is over 8 hours only with ground time."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Lucia Ferrante',
    'traveller_title': 'Principal Consultant',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'home_country': 'US',
    'on_leadership_team': False,
    'origin': 'BOS',
    'destination': 'BOG',
    'travel_date': dated('+29d>work'),
    'return_date': '',
    'booking_date': dated('+0d'),
    'purpose': 'Customer implementation workshop in Bogota',
    'purpose_kind': 'CUSTOMER_VISIT',
    'medical_need_on_file': False,
    'sign_offs': [{'role': 'VICE_PRESIDENT', 'name': 'Alan Prescott', 'subject': 'BUSINESS_CLASS'}],
    'colleagues_on_flights': [],
    'tickets_held': [],
    'driving_minutes': 0,
    'requested_cabin': 'BUSINESS',
    'wants_upgradeable_fare': False,
    'loyalty_airline': '',
}
EXPECTED, ACCEPTED = decide("004", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
