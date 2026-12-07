"""Use case 002 of eu-rail-flight-policy: the student's scenario heron-cobble."""

from booking import check_decision, decide

# What the traveller's message, quoted in the prompt, and the travel desk's note say.
FACTS = {'requested_cabin': 'BUSINESS', 'wants_refundable': False, 'risk_of_change': False, 'chosen_airline': '', 'avoids_unrequired_hours': False, 'rail_km': 0, 'rail_fare_cents': 0, 'rail_minutes': 0, 'air_justification': ''}
EXPECTED, ACCEPTED = decide("002", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
