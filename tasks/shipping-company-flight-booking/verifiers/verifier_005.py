"""Use case 005 of shipping-company-flight-booking: the trip as the message gives it."""

from booking import check_answer, dated, expected

RECORD = {'traveller_name': 'Kenji Watanabe', 'traveller_type': 'NON_EMPLOYEE', 'origin': {'code': 'SEA', 'country': 'US', 'continent': 'NA'}, 'destination': {'code': 'NRT', 'country': 'JP', 'continent': 'AS'}, 'booking_date': dated('+0d'), 'date_mode': 'FLEXIBLE', 'date_from': dated('+4d'), 'date_to': dated('+10d'), 'wants_business': True, 'wants_checked_bag': False}
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, "005", RECORD)
