"""Use case 004 of blackbaud-flight-policy: the student's scenario vellum-ash."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, asks for.
FACTS = {'requested_cabin': 'BUSINESS', 'wants_upgradeable_fare': False, 'loyalty_airline': ''}
EXPECTED, ACCEPTED = decide("004", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
