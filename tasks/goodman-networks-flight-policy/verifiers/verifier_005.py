"""Use case 005 of goodman-networks-flight-policy: the student's scenario cinder-moss."""

from booking import check_decision, decide

# What the traveller's message, quoted in the prompt, says.
FACTS = {'requested_cabin': 'ECONOMY', 'requested_departure': '', 'wants_nonstop': False, 'loyalty_airline': ''}
EXPECTED, ACCEPTED = decide("005", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
