"""Use case 003 of defra-flight-policy: the student's scenario quillwort-ness."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, says.
FACTS = {'requested_cabin': 'FIRST', 'straight_to_work': True, 'date_fixed': True, 'feels_unsafe': False, 'manager_reachable': True}
EXPECTED, ACCEPTED = decide("003", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
