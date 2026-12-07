"""Use case 001 of standex-flight-policy: the student's scenario maple-onyx."""

from booking import check_answer, dated, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Graham Pike', 'traveller_title': 'Applications Engineer', 'passenger': 'EMPLOYEE', 'accompanies': '', 'origin': 'BOS', 'destination': 'SFO', 'travel_date': dated("+21d"), 'booking_date': dated("+0d"), 'requested_departure': '08:00', 'purpose': 'Customer design review in San Francisco', 'purpose_kind': 'CUSTOMER_VISIT', 'requested_cabin': 'ECONOMY', 'wants_nonstop': False, 'chosen_airline': '', 'wants_refundable': False, 'dates_may_move': False, 'doctor_note_on_file': False, 'sign_offs': [], 'car_rental_days': 0}
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, "001", RECORD)
