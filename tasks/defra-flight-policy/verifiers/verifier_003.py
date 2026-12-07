"""Use case 003 of defra-flight-policy: the student's scenario quillwort-ness."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the booking day and
# the sign-offs' notes are not used by the rules).
FACTS = {'traveller_name': 'Eleanor Rhys', 'traveller_title': 'Lead Negotiator, Food Security', 'origin': 'LHR', 'destination': 'DOH', 'travel_date': dated('+28d>work'), 'booking_date': dated('+0d'), 'business_starts': dated('+28d>work') + ' 20:00', 'purpose': 'Food security agreement talks in Doha', 'purpose_kind': 'NEGOTIATION', 'requested_cabin': 'FIRST', 'straight_to_work': True, 'date_fixed': True, 'health_letter_on_file': False, 'first_is_business_grade': False, 'feels_unsafe': False, 'manager_reachable': True, 'sign_offs': [{'role': 'MANAGER', 'name': 'Gareth Pryce', 'subject': 'AIR_TRAVEL', 'outcome': 'GIVEN', 'note': ''}]}
EXPECTED, ACCEPTED = decide("003", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
