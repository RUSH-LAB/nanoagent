"""Use case 002 of iucn-flight-policy: the student's scenario kestrel-mire."""

from booking import check_decision, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the purpose in words and
# the notes are not used by the rules).
FACTS = {'traveller_name': 'Claire Fontaine', 'traveller_title': 'Senior Programme Officer, Marine and Polar', 'staff_category': 'STAFF_MEMBER', 'duty_station': 'HEADQUARTERS', 'rank': 'STAFF', 'origin': 'ZRH', 'destination': 'DXB', 'travel_date': '2027-01-18', 'booking_date': '2026-12-03', 'purpose': "Gulf mangrove restoration partners' meeting", 'purpose_kind': 'MEETING', 'personal_part': 'NO_PERSONAL_PART', 'requested_cabin': 'BUSINESS', 'wants_nonstop': False, 'dates_may_change': False, 'rail_minutes': 0, 'ticket_paid_by': 'IUCN', 'funding': "Core funds of the traveller's own programme", 'own_cost_centre': True, 'donor_cabin_terms': 'NOT_STATED', 'medical_certificate_date': '2026-03-05', 'risk_check': 'NO_SPECIAL_RISK', 'accompanies_flight': '', 'sign_offs': [{'role': 'LINE_MANAGER', 'name': 'Henrik Larsen', 'subject': 'TRAVEL_AUTHORIZATION'}], 'notes': ['The traveller next sees the specialist in March 2027, so Human Resources will receive no newer certificate before this trip.']}
EXPECTED, ACCEPTED = decide("002", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
