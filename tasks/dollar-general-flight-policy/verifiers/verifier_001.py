"""Use case 001 of dollar-general-flight-policy: a requested 8am departure; the cheaper flights leave outside the two-hour window."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Calvin Shaw',
    'traveller_title': 'Real Estate Manager',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'workplace': 'STORE_SUPPORT_CENTER',
    'department': 'Real Estate',
    'is_officer': False,
    'origin': 'PHL',
    'destination': 'DFW',
    'travel_date': dated('+35d>work'),
    'booking_date': dated('+0d'),
    'purpose': 'Site visits for new store locations around Dallas',
    'purpose_kind': 'SITE_SELECTION',
    'hardship_on_file': False,
    'sign_offs': [{'role': 'SENIOR_MANAGER', 'name': 'Angela Moss', 'title': 'Senior Manager, Real Estate', 'subject': 'TRIP', 'written_to_travel_administrator': False}],
    'colleagues_on_flights': [],
    'requested_cabin': 'ECONOMY',
    'requested_routing': 'ANY',
    'requested_time': '08:00',
    'requested_time_is_arrival': False,
    'preferred_airline': '',
    'personal_travel_date': '',
    'late_booking_reason': '',
}
EXPECTED, ACCEPTED = decide("001", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
