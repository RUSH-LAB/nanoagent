"""Use case 003 of standex-flight-policy: the student's scenario kiln-meadow."""

from booking import check_answer, dated, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Rita Szabo', 'traveller_title': 'Purchasing Manager', 'passenger': 'EMPLOYEE', 'accompanies': '', 'origin': 'BOS', 'destination': 'ATL', 'travel_date': dated("+24d"), 'booking_date': dated("+0d"), 'requested_departure': '', 'purpose': 'Supplier visit in Atlanta', 'purpose_kind': 'CUSTOMER_VISIT', 'requested_cabin': 'ECONOMY', 'wants_nonstop': False, 'chosen_airline': 'Delta Air Lines', 'wants_refundable': False, 'dates_may_move': False, 'doctor_note_on_file': False, 'sign_offs': [], 'car_rental_days': 0}
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, "003", RECORD)
