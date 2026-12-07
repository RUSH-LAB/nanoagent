"""Use case 001 of thornton-tomasetti-flight-policy: the student's scenario dune-orchard."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the purpose in words and
# the notes are not used by the rules).
FACTS = {'traveller_name': 'Samuel Okoro', 'traveller_title': 'Senior Engineer', 'passenger': 'EMPLOYEE', 'origin': 'JFK', 'destination': 'LAX', 'travel_date': dated("+2d"), 'booking_date': dated("+0d"), 'purpose': 'Seismic retrofit meeting with the owner', 'purpose_kind': 'CLIENT_MEETING', 'client_reimburses_trip': False, 'project_cost': False, 'requested_cabin': 'BUSINESS', 'requested_routing': 'ANY', 'traveller_pays_upgrade': False, 'special_needs_on_file': False, 'urgent_cannot_postpone': False, 'rest_needed_on_arrival': False, 'extra_costs_if_cheapest_cents': 0, 'sign_offs': [], 'recent_flights': []}
EXPECTED, ACCEPTED = decide("001", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
