"""Use case 004 of dollar-general-flight-policy: the student's scenario wren-cobble."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, asks for.
FACTS = {'requested_cabin': 'ECONOMY', 'requested_routing': 'ANY', 'requested_time': '', 'requested_time_is_arrival': False, 'preferred_airline': '', 'personal_travel_date': '', 'late_booking_reason': 'The year-end inventory count came up short and the recount starts Monday'}
EXPECTED, ACCEPTED = decide("004", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
