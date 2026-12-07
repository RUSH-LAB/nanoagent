"""Use case 005 of iucn-flight-policy: the student's scenario hollin-sand."""

from booking import check_decision, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the purpose in words and
# the notes are not used by the rules).
FACTS = {'traveller_name': 'Anna Weber', 'traveller_title': 'Senior Finance Officer, Donor Relations', 'staff_category': 'STAFF_MEMBER', 'duty_station': 'HEADQUARTERS', 'rank': 'STAFF', 'origin': 'ZRH', 'destination': 'FRA', 'travel_date': '2027-02-04', 'booking_date': '2027-01-07', 'purpose': 'Portfolio review with KfW Development Bank', 'purpose_kind': 'MEETING', 'personal_part': 'NO_PERSONAL_PART', 'requested_cabin': 'ECONOMY', 'wants_nonstop': False, 'dates_may_change': False, 'rail_minutes': 239, 'ticket_paid_by': 'IUCN', 'funding': "Core funds of the traveller's own programme", 'own_cost_centre': True, 'donor_cabin_terms': 'NOT_STATED', 'medical_certificate_date': '', 'risk_check': 'NO_SPECIAL_RISK', 'accompanies_flight': '', 'sign_offs': [{'role': 'LINE_MANAGER', 'name': 'Marc Dubois', 'subject': 'TRAVEL_AUTHORIZATION'}], 'notes': ['Any train ticket for this trip is bought separately through the rail desk, not through this flight booking.']}
EXPECTED, ACCEPTED = decide("005", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
