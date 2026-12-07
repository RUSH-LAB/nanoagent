"""Use case 002 of dollar-general-flight-policy: a nonstop asked for, but a connection saves exactly $100."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Rachel Kim',
    'traveller_title': 'Pricing Manager',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'workplace': 'STORE_SUPPORT_CENTER',
    'department': 'Pricing',
    'is_officer': False,
    'origin': 'DEN',
    'destination': 'BOS',
    'travel_date': dated('+35d>work'),
    'booking_date': dated('+0d'),
    'purpose': 'Pricing workshop with the Northeast region',
    'purpose_kind': 'INTERNAL_MEETING',
    'hardship_on_file': False,
    'sign_offs': [{'role': 'SENIOR_MANAGER', 'name': 'Monica Hale', 'title': 'Senior Manager, Pricing', 'subject': 'TRIP', 'written_to_travel_administrator': False}],
    'colleagues_on_flights': [],
    'requested_cabin': 'ECONOMY',
    'requested_routing': 'NONSTOP',
    'requested_time': '',
    'requested_time_is_arrival': False,
    'preferred_airline': '',
    'personal_travel_date': '',
    'late_booking_reason': '',
}
EXPECTED, ACCEPTED = decide("002", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
