"""Use case 001 of defra-flight-policy: the student's scenario samphire-dyke."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, says.
FACTS = {'requested_cabin': 'ECONOMY', 'straight_to_work': False, 'date_fixed': True, 'feels_unsafe': False, 'manager_reachable': True}
EXPECTED, ACCEPTED = decide("001", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
