"""Use case 002 of goodman-networks-flight-policy: the student's scenario yarrow-fern."""

from booking import check_decision, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Nadia Brooks', 'traveller_title': 'Fiber Technician', 'passenger': 'EMPLOYEE', 'accompanies': '', 'origin': 'DFW', 'destination': 'MSP', 'travel_date': '2027-02-11', 'booking_date': '2027-01-12', 'purpose': 'Two-day fiber splicing certification course', 'purpose_kind': 'TRAINING', 'requested_cabin': 'ECONOMY', 'requested_departure': '', 'wants_nonstop': False, 'loyalty_airline': '', 'trip_estimate_cents': 75100, 'sign_offs': [{'role': 'DIRECTOR', 'name': 'Paul Whitaker', 'subject': 'TRIP'}], 'travelling_with': [], 'group_size': 1, 'notes': []}
EXPECTED, ACCEPTED = decide("002", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
