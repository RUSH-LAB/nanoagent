"""Use case 004 of standex-flight-policy: the student's scenario rowan-slate."""

from booking import check_answer, dated, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Ben Alvarez', 'traveller_title': 'Spouse of Nora Alvarez, Marketing Communications Manager', 'passenger': 'SPOUSE_OR_COMPANION', 'accompanies': 'Nora Alvarez', 'origin': 'BOS', 'destination': 'LAS', 'travel_date': dated("+28d"), 'booking_date': dated("+0d"), 'requested_departure': '', 'purpose': 'Sightseeing while his wife works the trade show', 'purpose_kind': 'PERSONAL', 'requested_cabin': 'ECONOMY', 'wants_nonstop': False, 'chosen_airline': '', 'wants_refundable': False, 'dates_may_move': False, 'doctor_note_on_file': False, 'sign_offs': [], 'car_rental_days': 0}
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
