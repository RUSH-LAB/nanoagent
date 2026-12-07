"""Use case 003 of iucn-flight-policy: the student's scenario gannet-rill."""

from booking import check_decision, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the purpose in words and
# the notes are not used by the rules).
FACTS = {'traveller_name': 'Thomas Keller', 'traveller_title': 'Programme Officer, Species Survival', 'staff_category': 'STAFF_MEMBER', 'duty_station': 'HEADQUARTERS', 'rank': 'STAFF', 'origin': 'ZRH', 'destination': 'NBO', 'travel_date': '2027-02-07', 'booking_date': '2027-01-08', 'purpose': 'Regional programme planning week at the Nairobi office', 'purpose_kind': 'MEETING', 'personal_part': 'NO_PERSONAL_PART', 'requested_cabin': 'PREMIUM_ECONOMY', 'wants_nonstop': False, 'dates_may_change': False, 'rail_minutes': 0, 'ticket_paid_by': 'IUCN', 'funding': "Core funds of the traveller's own programme", 'own_cost_centre': True, 'donor_cabin_terms': 'NOT_STATED', 'medical_certificate_date': '', 'risk_check': 'NO_SPECIAL_RISK', 'accompanies_flight': '', 'sign_offs': [{'role': 'LINE_MANAGER', 'name': 'Sofia Lindgren', 'subject': 'TRAVEL_AUTHORIZATION'}], 'notes': ['The return is not yet planned: after the planning week the traveller may go on to field work elsewhere in the region, and that travel will be booked separately.']}
EXPECTED, ACCEPTED = decide("003", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
