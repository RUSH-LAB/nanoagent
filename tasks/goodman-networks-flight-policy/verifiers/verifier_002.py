"""Use case 002 of goodman-networks-flight-policy: the student's scenario yarrow-fern."""

from booking import check_decision, decide

# What the traveller's message, quoted in the prompt, says.
FACTS = {'requested_cabin': 'ECONOMY', 'requested_departure': '', 'wants_nonstop': False, 'loyalty_airline': ''}
EXPECTED, ACCEPTED = decide("002", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
