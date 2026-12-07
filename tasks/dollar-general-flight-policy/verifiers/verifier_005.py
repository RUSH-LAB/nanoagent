"""Use case 005 of dollar-general-flight-policy: the student's scenario mallow-spire."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, asks for.
FACTS = {'requested_cabin': 'ECONOMY', 'requested_routing': 'ANY', 'requested_time': '', 'requested_time_is_arrival': False, 'preferred_airline': '', 'personal_travel_date': '2027-03-13', 'late_booking_reason': ''}
EXPECTED, ACCEPTED = decide("005", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
