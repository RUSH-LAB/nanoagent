"""Use case 003 of thornton-tomasetti-flight-policy: the student's scenario quartz-hollow."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the purpose in words and
# the notes are not used by the rules).
FACTS = {'traveller_name': 'Mei Tanaka', 'traveller_title': 'Computational Engineer', 'passenger': 'EMPLOYEE', 'origin': 'JFK', 'destination': 'DXB', 'travel_date': dated("+5d"), 'booking_date': dated("+0d"), 'purpose': 'Internal software training at the Dubai office', 'purpose_kind': 'TRAINING', 'client_reimburses_trip': False, 'project_cost': False, 'requested_cabin': 'BUSINESS', 'requested_routing': 'ANY', 'traveller_pays_upgrade': False, 'special_needs_on_file': False, 'urgent_cannot_postpone': False, 'rest_needed_on_arrival': False, 'extra_costs_if_cheapest_cents': 0, 'sign_offs': [{'role': 'MANAGING_PRINCIPAL', 'name': 'Rafael Ortiz', 'subject': 'CABIN_UPGRADE', 'extra_fare_judged_reasonable': True}], 'recent_flights': [{'date': dated("-3d"), 'origin': 'JFK', 'destination': 'BOS', 'scheduled_minutes': 75}, {'date': dated("-40d"), 'origin': 'HKG', 'destination': 'JFK', 'scheduled_minutes': 950}]}
EXPECTED, ACCEPTED = decide("003", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
