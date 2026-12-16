"""Use case 005 of defra-flight-policy: the student's scenario teasel-croft."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the booking day and
# the sign-offs' notes are not used by the rules).
FACTS = {'traveller_name': 'Joseph Kariuki', 'traveller_title': 'Fisheries Science Adviser', 'origin': 'IST', 'destination': 'LHR', 'travel_date': dated('+0d'), 'booking_date': dated('+0d'), 'business_starts': dated('+3d>work') + ' 09:00', 'purpose': 'Return to London from the Black Sea fisheries meeting in Istanbul', 'purpose_kind': 'RETURN_FROM_DUTY', 'requested_cabin': 'ECONOMY', 'straight_to_work': False, 'date_fixed': False, 'health_letter_on_file': False, 'first_is_business_grade': False, 'feels_unsafe': True, 'manager_reachable': False, 'sign_offs': []}
EXPECTED, ACCEPTED = decide("005", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
