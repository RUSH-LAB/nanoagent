"""Use case 003 of blackbaud-flight-policy: the student's scenario pearl-thistle."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, asks for.
FACTS = {'requested_cabin': 'BUSINESS', 'wants_upgradeable_fare': False, 'loyalty_airline': ''}
EXPECTED, ACCEPTED = decide("003", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
