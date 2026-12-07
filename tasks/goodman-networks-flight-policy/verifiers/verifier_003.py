"""Use case 003 of goodman-networks-flight-policy: the student's scenario gorse-lantern."""

from booking import check_decision, dated, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Siobhan Keane', 'traveller_title': 'Principal RF Consultant', 'passenger': 'EMPLOYEE', 'accompanies': '', 'origin': 'BOS', 'destination': 'DUB', 'travel_date': dated("+32d"), 'booking_date': dated("+0d"), 'purpose': 'Radio access network audit for an Irish operator', 'purpose_kind': 'CUSTOMER_MEETING', 'requested_cabin': 'BUSINESS', 'requested_departure': '', 'wants_nonstop': False, 'loyalty_airline': '', 'trip_estimate_cents': 390000, 'sign_offs': [{'role': 'EXECUTIVE_VP', 'name': 'Leonard Haynes', 'subject': 'TRIP'}], 'travelling_with': [], 'group_size': 1, 'notes': []}
EXPECTED, ACCEPTED = decide("003", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
