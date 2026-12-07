"""Use case 002 of blackbaud-flight-policy: the student's scenario kelp-meadow."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, asks for.
FACTS = {'requested_cabin': 'ECONOMY', 'wants_upgradeable_fare': False, 'loyalty_airline': ''}
EXPECTED, ACCEPTED = decide("002", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
