"""Use case 005 of dollar-general-flight-policy: a personal day to leave earlier, which costs more than the business day."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Ethan Cole',
    'traveller_title': 'Inventory Planning Manager',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'workplace': 'STORE_SUPPORT_CENTER',
    'department': 'Inventory Planning',
    'is_officer': False,
    'origin': 'ATL',
    'destination': 'DEN',
    'travel_date': dated('+33d>sat+2d>work'),
    'booking_date': dated('+0d'),
    'purpose': 'Inventory planning summit in Denver, Monday morning',
    'purpose_kind': 'CONFERENCE',
    'hardship_on_file': False,
    'sign_offs': [{'role': 'SENIOR_MANAGER', 'name': 'Victor Lam', 'title': 'Senior Manager, Inventory Planning', 'subject': 'TRIP', 'written_to_travel_administrator': False}, {'role': 'COMPANY_OFFICER', 'name': 'Andrea Whitfield', 'title': 'Executive Vice President, Supply Chain (a Company officer; Inventory Planning reports to her)', 'subject': 'COMBINED_PERSONAL_TRAVEL', 'written_to_travel_administrator': True}],
    'colleagues_on_flights': [],
    'requested_cabin': 'ECONOMY',
    'requested_routing': 'ANY',
    'requested_time': '',
    'requested_time_is_arrival': False,
    'preferred_airline': '',
    'personal_travel_date': dated('+33d>sat+2d>work-6d>sat'),
    'late_booking_reason': '',
}
EXPECTED, ACCEPTED = decide("005", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
