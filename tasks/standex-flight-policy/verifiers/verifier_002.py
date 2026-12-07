"""Use case 002 of standex-flight-policy: the student's scenario gorse-lumen."""

from booking import check_answer, dated, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Hannah Okafor', 'traveller_title': 'Channel Marketing Manager', 'passenger': 'EMPLOYEE', 'accompanies': '', 'origin': 'BOS', 'destination': 'MIA', 'travel_date': dated("+22d"), 'booking_date': dated("+0d"), 'requested_departure': '', 'purpose': 'Regional distributor meeting in Miami', 'purpose_kind': 'CUSTOMER_VISIT', 'requested_cabin': 'PREMIUM_ECONOMY', 'wants_nonstop': False, 'chosen_airline': '', 'wants_refundable': False, 'dates_may_move': False, 'doctor_note_on_file': False, 'sign_offs': [], 'car_rental_days': 0}
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
