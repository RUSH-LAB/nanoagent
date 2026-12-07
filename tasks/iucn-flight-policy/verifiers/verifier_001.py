"""Use case 001 of iucn-flight-policy: the student's scenario whin-shaw."""

from booking import check_decision, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the purpose in words and
# the notes are not used by the rules).
FACTS = {'traveller_name': 'Elena Petrova', 'traveller_title': 'Senior Programme Manager, World Heritage', 'staff_category': 'STAFF_MEMBER', 'duty_station': 'HEADQUARTERS', 'rank': 'STAFF', 'origin': 'ZRH', 'destination': 'JNB', 'travel_date': '2027-02-14', 'booking_date': '2027-01-13', 'purpose': "World Heritage site managers' workshop for southern Africa", 'purpose_kind': 'WORKSHOP', 'personal_part': 'NO_PERSONAL_PART', 'requested_cabin': 'BUSINESS', 'wants_nonstop': False, 'dates_may_change': False, 'rail_minutes': 0, 'ticket_paid_by': 'IUCN', 'funding': "Core funds of the traveller's own programme", 'own_cost_centre': True, 'donor_cabin_terms': 'NOT_STATED', 'medical_certificate_date': '', 'risk_check': 'NO_SPECIAL_RISK', 'accompanies_flight': '', 'sign_offs': [{'role': 'LINE_MANAGER', 'name': 'Jonas Berg', 'subject': 'TRAVEL_AUTHORIZATION'}, {'role': 'REGIONAL_DIRECTOR', 'name': 'Nomvula Mokoena', 'subject': 'BUSINESS_CLASS'}], 'notes': ["The traveller returns from field missions in Asia on February 13th and opens the World Heritage site managers' workshop in Johannesburg on the morning of the 15th, with no time to recover between the two."]}
EXPECTED, ACCEPTED = decide("001", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
