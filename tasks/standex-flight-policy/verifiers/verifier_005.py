"""Use case 005 of standex-flight-policy: the student's scenario willow-gale."""

from booking import check_answer, dated, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Arjun Mehta', 'traveller_title': 'Supplier Development Manager', 'passenger': 'EMPLOYEE', 'accompanies': '', 'origin': 'ORD', 'destination': 'HKG', 'travel_date': dated("+28d"), 'booking_date': dated("+0d"), 'requested_departure': '', 'purpose': 'Supplier development program in Hong Kong', 'purpose_kind': 'PROJECT_WORK', 'requested_cabin': 'BUSINESS', 'wants_nonstop': False, 'chosen_airline': '', 'wants_refundable': False, 'dates_may_move': False, 'doctor_note_on_file': False, 'sign_offs': [], 'car_rental_days': 0}
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, "005", RECORD)
