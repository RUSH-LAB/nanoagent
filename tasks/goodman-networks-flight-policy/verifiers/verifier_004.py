"""Use case 004 of goodman-networks-flight-policy: the student's scenario kiln-sorrel."""

from booking import check_decision, dated, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Hector Villanueva', 'traveller_title': 'Deployment Manager', 'passenger': 'EMPLOYEE', 'accompanies': '', 'origin': 'DFW', 'destination': 'ORD', 'travel_date': dated("+29d"), 'booking_date': dated("+0d"), 'purpose': "Quarterly deployment review at the carrier's Chicago office", 'purpose_kind': 'CUSTOMER_MEETING', 'requested_cabin': 'ECONOMY', 'requested_departure': '09:00', 'wants_nonstop': False, 'loyalty_airline': '', 'trip_estimate_cents': 46000, 'sign_offs': [{'role': 'MANAGER', 'name': 'Karen Ostrowski', 'subject': 'TRIP'}], 'travelling_with': [], 'group_size': 1, 'notes': []}
EXPECTED, ACCEPTED = decide("004", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
