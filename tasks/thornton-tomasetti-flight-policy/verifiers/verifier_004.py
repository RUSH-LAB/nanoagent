"""Use case 004 of thornton-tomasetti-flight-policy: the student's scenario kestrel-loom."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the purpose in words and
# the notes are not used by the rules).
FACTS = {'traveller_name': 'Ben Achebe', 'traveller_title': 'Engineer', 'passenger': 'EMPLOYEE', 'origin': 'BOS', 'destination': 'AUS', 'travel_date': dated("+9d"), 'booking_date': dated("+0d"), 'purpose': 'Client meeting on a laboratory building', 'purpose_kind': 'CLIENT_MEETING', 'client_reimburses_trip': False, 'project_cost': False, 'requested_cabin': 'ECONOMY', 'requested_routing': 'NONSTOP', 'traveller_pays_upgrade': False, 'special_needs_on_file': False, 'urgent_cannot_postpone': False, 'rest_needed_on_arrival': False, 'extra_costs_if_cheapest_cents': 0, 'sign_offs': [], 'recent_flights': []}
EXPECTED, ACCEPTED = decide("004", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
