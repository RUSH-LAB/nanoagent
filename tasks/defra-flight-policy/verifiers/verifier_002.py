"""Use case 002 of defra-flight-policy: the student's scenario kingcup-beck."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, says.
FACTS = {'requested_cabin': 'BUSINESS', 'straight_to_work': False, 'date_fixed': True, 'feels_unsafe': False, 'manager_reachable': True}
EXPECTED, ACCEPTED = decide("002", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
