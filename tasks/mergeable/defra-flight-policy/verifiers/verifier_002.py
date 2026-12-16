"""Use case 002 of defra-flight-policy: the student's scenario kingcup-beck."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the booking day and
# the sign-offs' notes are not used by the rules).
FACTS = {'traveller_name': 'Alison Whitfield', 'traveller_title': 'Chief Soil Scientist', 'origin': 'LHR', 'destination': 'PEK', 'travel_date': dated('+31d>work-2d'), 'booking_date': dated('+0d'), 'business_starts': dated('+31d>work') + ' 09:00', 'purpose': 'UK-China soil science dialogue in Beijing', 'purpose_kind': 'CONFERENCE', 'requested_cabin': 'BUSINESS', 'straight_to_work': False, 'date_fixed': True, 'health_letter_on_file': False, 'first_is_business_grade': False, 'feels_unsafe': False, 'manager_reachable': True, 'sign_offs': [{'role': 'MANAGER', 'name': 'Gareth Pryce', 'subject': 'AIR_TRAVEL', 'outcome': 'GIVEN', 'note': ''}, {'role': 'MANAGER', 'name': 'Gareth Pryce', 'subject': 'BUSINESS_CLASS', 'outcome': 'GIVEN', 'note': ''}]}
EXPECTED, ACCEPTED = decide("002", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
