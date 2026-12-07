"""Use case 005 of thornton-tomasetti-flight-policy: the student's scenario linden-spire."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the purpose in words and
# the notes are not used by the rules).
FACTS = {'traveller_name': 'Priya Raman', 'traveller_title': 'Senior Project Engineer', 'passenger': 'EMPLOYEE', 'origin': 'LHR', 'destination': 'JFK', 'travel_date': dated("+10d"), 'booking_date': dated("+0d"), 'purpose': 'Client design review on arrival', 'purpose_kind': 'CLIENT_MEETING', 'client_reimburses_trip': False, 'project_cost': False, 'requested_cabin': 'BUSINESS', 'requested_routing': 'ANY', 'traveller_pays_upgrade': False, 'special_needs_on_file': False, 'urgent_cannot_postpone': False, 'rest_needed_on_arrival': True, 'extra_costs_if_cheapest_cents': 0, 'sign_offs': [{'role': 'OFFICE_DIRECTOR', 'name': 'Rachel Oyelaran', 'subject': 'CABIN_UPGRADE', 'extra_fare_judged_reasonable': True}], 'recent_flights': []}
EXPECTED, ACCEPTED = decide("005", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
