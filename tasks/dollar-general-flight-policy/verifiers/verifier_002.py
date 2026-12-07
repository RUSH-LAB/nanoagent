"""Use case 002 of dollar-general-flight-policy: the student's scenario hazel-tarn."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, asks for.
FACTS = {'requested_cabin': 'ECONOMY', 'requested_routing': 'NONSTOP', 'requested_time': '', 'requested_time_is_arrival': False, 'preferred_airline': '', 'personal_travel_date': '', 'late_booking_reason': ''}
EXPECTED, ACCEPTED = decide("002", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
