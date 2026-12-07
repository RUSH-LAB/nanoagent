"""Use case 005 of defra-flight-policy: the student's scenario teasel-croft."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, says.
FACTS = {'requested_cabin': 'ECONOMY', 'straight_to_work': False, 'date_fixed': False, 'feels_unsafe': True, 'manager_reachable': False}
EXPECTED, ACCEPTED = decide("005", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
