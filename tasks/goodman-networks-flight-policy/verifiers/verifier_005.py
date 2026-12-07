"""Use case 005 of goodman-networks-flight-policy: the student's scenario cinder-moss."""

from booking import check_decision, dated, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Owen Fairley', 'traveller_title': 'Senior Design Engineer', 'passenger': 'EMPLOYEE', 'accompanies': '', 'origin': 'DFW', 'destination': 'BOS', 'travel_date': dated("+29d"), 'booking_date': dated("+0d"), 'purpose': 'Small-cell design review with the customer', 'purpose_kind': 'CUSTOMER_MEETING', 'requested_cabin': 'ECONOMY', 'requested_departure': '', 'wants_nonstop': False, 'loyalty_airline': '', 'trip_estimate_cents': 91000, 'sign_offs': [{'role': 'VICE_PRESIDENT', 'name': 'Angela Ruiz', 'subject': 'TRIP'}], 'travelling_with': [], 'group_size': 1, 'notes': []}
EXPECTED, ACCEPTED = decide("005", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
