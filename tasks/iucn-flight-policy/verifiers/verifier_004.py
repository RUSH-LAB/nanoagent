"""Use case 004 of iucn-flight-policy: the student's scenario rushy-knap."""

from booking import check_decision, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the purpose in words and
# the notes are not used by the rules).
FACTS = {'traveller_name': 'Nora Albrecht', 'traveller_title': 'Programme Officer, Business and Biodiversity', 'staff_category': 'STAFF_MEMBER', 'duty_station': 'HEADQUARTERS', 'rank': 'STAFF', 'origin': 'ZRH', 'destination': 'IST', 'travel_date': '2027-02-17', 'booking_date': '2027-01-19', 'purpose': 'Forest landscape restoration workshop with Turkish partners', 'purpose_kind': 'WORKSHOP', 'personal_part': 'NO_PERSONAL_PART', 'requested_cabin': 'ECONOMY', 'wants_nonstop': True, 'dates_may_change': False, 'rail_minutes': 0, 'ticket_paid_by': 'IUCN', 'funding': "Core funds of the traveller's own programme", 'own_cost_centre': True, 'donor_cabin_terms': 'NOT_STATED', 'medical_certificate_date': '', 'risk_check': 'NO_SPECIAL_RISK', 'accompanies_flight': '', 'sign_offs': [{'role': 'LINE_MANAGER', 'name': 'Marc Dubois', 'subject': 'TRAVEL_AUTHORIZATION'}], 'notes': []}
EXPECTED, ACCEPTED = decide("004", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
