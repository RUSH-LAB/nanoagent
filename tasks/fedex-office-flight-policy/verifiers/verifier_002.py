"""Use case 002 of fedex-office-flight-policy: the student's scenario hazel-tarn."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, asks for.
FACTS = {'requested_cabin': 'ECONOMY', 'requested_routing': 'NONSTOP', 'requested_airline': '', 'traveller_pays_difference': False, 'business_travel_date': '2027-02-10'}
EXPECTED, ACCEPTED = decide("002", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
