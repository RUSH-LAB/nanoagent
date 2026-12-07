"""Use case 002 of thornton-tomasetti-flight-policy: the student's scenario marble-canopy."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the purpose in words and
# the notes are not used by the rules).
FACTS = {'traveller_name': 'Daniel Brooks', 'traveller_title': 'Field Engineer', 'passenger': 'EMPLOYEE', 'origin': 'LGA', 'destination': 'IAH', 'travel_date': dated("+5d"), 'booking_date': dated("+0d"), 'purpose': 'Concrete pour inspection at a hospital site', 'purpose_kind': 'PROJECT_SITE_WORK', 'client_reimburses_trip': False, 'project_cost': True, 'requested_cabin': 'BUSINESS', 'requested_routing': 'ANY', 'traveller_pays_upgrade': False, 'special_needs_on_file': False, 'urgent_cannot_postpone': False, 'rest_needed_on_arrival': False, 'extra_costs_if_cheapest_cents': 31000, 'sign_offs': [], 'recent_flights': []}
EXPECTED, ACCEPTED = decide("002", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
