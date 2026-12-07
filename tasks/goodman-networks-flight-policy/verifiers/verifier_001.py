"""Use case 001 of goodman-networks-flight-policy: the student's scenario plover-dune."""

from booking import check_decision, dated, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Kai Nakamura', 'traveller_title': 'Senior Network Planner', 'passenger': 'EMPLOYEE', 'accompanies': '', 'origin': 'DFW', 'destination': 'HNL', 'travel_date': dated("+29d"), 'booking_date': dated("+0d"), 'purpose': 'Island network survey for a wireless carrier', 'purpose_kind': 'CUSTOMER_SITE_WORK', 'requested_cabin': 'BUSINESS', 'requested_departure': '', 'wants_nonstop': False, 'loyalty_airline': '', 'trip_estimate_cents': 104000, 'sign_offs': [{'role': 'VICE_PRESIDENT', 'name': 'Angela Ruiz', 'subject': 'TRIP'}, {'role': 'VICE_PRESIDENT', 'name': 'Angela Ruiz', 'subject': 'BUSINESS_CLASS'}], 'travelling_with': [], 'group_size': 1, 'notes': []}
EXPECTED, ACCEPTED = decide("001", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
