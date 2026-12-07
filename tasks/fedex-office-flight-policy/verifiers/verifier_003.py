"""Use case 003 of fedex-office-flight-policy: the student's scenario oak-lantern."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, asks for.
FACTS = {'requested_cabin': 'BUSINESS', 'requested_routing': 'ANY', 'requested_airline': '', 'traveller_pays_difference': False, 'business_travel_date': '2027-03-02'}
EXPECTED, ACCEPTED = decide("003", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
