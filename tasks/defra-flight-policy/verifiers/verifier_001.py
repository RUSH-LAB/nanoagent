"""Use case 001 of defra-flight-policy: the student's scenario samphire-dyke."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the booking day and
# the sign-offs' notes are not used by the rules).
FACTS = {'traveller_name': 'Grace Adeyemi', 'traveller_title': 'Wildlife Crime Enforcement Lead', 'origin': 'LHR', 'destination': 'SIN', 'travel_date': dated('+7d>work-1d'), 'booking_date': dated('+0d'), 'business_starts': dated('+7d>work') + ' 14:00', 'purpose': 'Wildlife trade enforcement conference in Singapore', 'purpose_kind': 'CONFERENCE', 'requested_cabin': 'ECONOMY', 'straight_to_work': False, 'date_fixed': True, 'health_letter_on_file': False, 'first_is_business_grade': False, 'feels_unsafe': False, 'manager_reachable': True, 'sign_offs': [{'role': 'MANAGER', 'name': 'Gareth Pryce', 'subject': 'AIR_TRAVEL', 'outcome': 'GIVEN', 'note': ''}]}
EXPECTED, ACCEPTED = decide("001", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
