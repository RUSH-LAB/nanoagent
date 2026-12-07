"""Use case 003 of shipping-company-flight-booking: the trip as the message gives it."""

from booking import check_answer, dated, expected

RECORD = {'traveller_name': 'Grant Kowalski', 'traveller_type': 'EMPLOYEE', 'origin': {'code': 'ORD', 'country': 'US', 'continent': 'NA'}, 'destination': {'code': 'LAX', 'country': 'US', 'continent': 'NA'}, 'booking_date': dated('+0d'), 'date_mode': 'FIXED', 'date_from': dated('+7d>work'), 'date_to': dated('+7d>work'), 'wants_business': True, 'wants_checked_bag': True}
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, "003", RECORD)
