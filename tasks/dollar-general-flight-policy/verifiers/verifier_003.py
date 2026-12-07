"""Use case 003 of dollar-general-flight-policy: a team trip where the two cheapest flights already carry four of the department."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Lauren Pike',
    'traveller_title': 'Buyer',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'workplace': 'STORE_SUPPORT_CENTER',
    'department': 'Merchandising',
    'is_officer': False,
    'origin': 'ORD',
    'destination': 'ATL',
    'travel_date': dated('+28d>work'),
    'booking_date': dated('+0d'),
    'purpose': "Merchandising line review at a vendor's Atlanta office",
    'purpose_kind': 'VENDOR_MEETING',
    'hardship_on_file': False,
    'sign_offs': [{'role': 'SENIOR_MANAGER', 'name': 'Karen Holt', 'title': 'Senior Manager, Merchandising Operations', 'subject': 'TRIP', 'written_to_travel_administrator': False}, {'role': 'SENIOR_MANAGER', 'name': 'Karen Holt', 'title': 'Senior Manager, Merchandising Operations', 'subject': 'GROUP_TRAVEL', 'written_to_travel_administrator': False}],
    'colleagues_on_flights': [{'name': 'Maya Lopez', 'title': 'Buyer', 'department': 'Merchandising', 'is_officer': False, 'flight_number': 'DL 1857', 'date': dated('+28d>work')}, {'name': 'Ryan Hart', 'title': 'Buyer', 'department': 'Merchandising', 'is_officer': False, 'flight_number': 'DL 1857', 'date': dated('+28d>work')}, {'name': 'Ellen Shaw', 'title': 'Senior Buyer', 'department': 'Merchandising', 'is_officer': False, 'flight_number': 'DL 1857', 'date': dated('+28d>work')}, {'name': 'Victor Huang', 'title': 'Merchandising Analyst', 'department': 'Merchandising', 'is_officer': False, 'flight_number': 'DL 1857', 'date': dated('+28d>work')}, {'name': 'Erin Walsh', 'title': 'Buyer', 'department': 'Merchandising', 'is_officer': False, 'flight_number': 'DL 580', 'date': dated('+28d>work')}, {'name': 'Jacob Stone', 'title': 'Senior Buyer', 'department': 'Merchandising', 'is_officer': False, 'flight_number': 'DL 580', 'date': dated('+28d>work')}, {'name': 'Priya Nair', 'title': 'Merchandising Analyst', 'department': 'Merchandising', 'is_officer': False, 'flight_number': 'DL 580', 'date': dated('+28d>work')}, {'name': 'Tom Becker', 'title': 'Assistant Buyer', 'department': 'Merchandising', 'is_officer': False, 'flight_number': 'DL 580', 'date': dated('+28d>work')}],
    'requested_cabin': 'ECONOMY',
    'requested_routing': 'ANY',
    'requested_time': '',
    'requested_time_is_arrival': False,
    'preferred_airline': '',
    'personal_travel_date': '',
    'late_booking_reason': '',
}
EXPECTED, ACCEPTED = decide("003", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
