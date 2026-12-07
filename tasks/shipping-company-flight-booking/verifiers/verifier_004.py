"""Use case 004 of shipping-company-flight-booking: the trip as the message gives it."""

from booking import check_answer, dated, expected

RECORD = {'traveller_name': 'Ingrid Larsen', 'traveller_type': 'CONSULTANT', 'origin': {'code': 'BOS', 'country': 'US', 'continent': 'NA'}, 'destination': {'code': 'YYZ', 'country': 'CA', 'continent': 'NA'}, 'booking_date': dated('+0d'), 'date_mode': 'FLEXIBLE', 'date_from': dated('+9d'), 'date_to': dated('+11d'), 'wants_business': False, 'wants_checked_bag': True}
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
