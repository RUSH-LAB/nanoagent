"""Use case 004 of fedex-office-flight-policy: the student's scenario nettle-bay."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, asks for.
FACTS = {'requested_cabin': 'FIRST', 'requested_routing': 'ANY', 'requested_airline': '', 'traveller_pays_difference': False, 'business_travel_date': '2027-02-04'}
EXPECTED, ACCEPTED = decide("004", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
