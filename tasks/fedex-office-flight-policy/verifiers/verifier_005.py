"""Use case 005 of fedex-office-flight-policy: the student's scenario vale-pewter."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, asks for.
FACTS = {'requested_cabin': 'BUSINESS', 'requested_routing': 'ANY', 'requested_airline': '', 'traveller_pays_difference': False, 'business_travel_date': '2027-03-04'}
EXPECTED, ACCEPTED = decide("005", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
