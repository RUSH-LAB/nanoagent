"""Use case 004 of defra-flight-policy: the student's scenario woodruff-staithe."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the booking day and
# the sign-offs' notes are not used by the rules).
FACTS = {'traveller_name': 'Ruth Adebayo', 'traveller_title': 'Biodiversity Partnerships Manager', 'origin': 'LHR', 'destination': 'JNB', 'travel_date': dated('+29d>work-2d'), 'booking_date': dated('+0d'), 'business_starts': dated('+29d>work') + ' 09:00', 'purpose': 'SADC biodiversity forum in Johannesburg', 'purpose_kind': 'CONFERENCE', 'requested_cabin': 'BUSINESS', 'straight_to_work': False, 'date_fixed': True, 'health_letter_on_file': False, 'first_is_business_grade': False, 'feels_unsafe': False, 'manager_reachable': True, 'sign_offs': [{'role': 'MANAGER', 'name': 'Helen Ashworth', 'subject': 'AIR_TRAVEL', 'outcome': 'GIVEN', 'note': ''}, {'role': 'MANAGER', 'name': 'Helen Ashworth', 'subject': 'BUSINESS_CLASS', 'outcome': 'AWAITED', 'note': ''}]}
EXPECTED, ACCEPTED = decide("004", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
