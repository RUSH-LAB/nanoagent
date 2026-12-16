"""Use case 004 of dollar-general-flight-policy: a trip booked less than a week ahead with a business reason but no officer approval."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Nathan Cho',
    'traveller_title': 'Inventory Control Manager',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'workplace': 'STORE_SUPPORT_CENTER',
    'department': 'Inventory Control',
    'is_officer': False,
    'origin': 'SEA',
    'destination': 'DEN',
    'travel_date': dated('+4d>work-1d'),
    'booking_date': dated('+0d'),
    'purpose': 'Lead the year-end inventory recount at the Denver distribution center',
    'purpose_kind': 'STORE_VISIT',
    'hardship_on_file': False,
    'sign_offs': [{'role': 'SENIOR_MANAGER', 'name': 'Olivia Grant', 'title': 'Senior Manager, Inventory Control', 'subject': 'TRIP', 'written_to_travel_administrator': False}],
    'colleagues_on_flights': [],
    'requested_cabin': 'ECONOMY',
    'requested_routing': 'ANY',
    'requested_time': '',
    'requested_time_is_arrival': False,
    'preferred_airline': '',
    'personal_travel_date': '',
    'late_booking_reason': 'The year-end inventory count came up short and the recount starts Monday',
}
EXPECTED, ACCEPTED = decide("004", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
