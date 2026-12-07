"""Use case 004 of goodman-networks-flight-policy: the student's scenario kiln-sorrel."""

from booking import check_decision, decide

# What the traveller's message, quoted in the prompt, says.
FACTS = {'requested_cabin': 'ECONOMY', 'requested_departure': '09:00', 'wants_nonstop': False, 'loyalty_airline': ''}
EXPECTED, ACCEPTED = decide("004", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
