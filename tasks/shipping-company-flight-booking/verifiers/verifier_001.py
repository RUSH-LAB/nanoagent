"""Use case 001 of shipping-company-flight-booking: the trip as the message gives it."""

from booking import check_answer, dated, expected

RECORD = {'traveller_name': 'Daniel Okafor', 'traveller_type': 'EMPLOYEE', 'origin': {'code': 'JFK', 'country': 'US', 'continent': 'NA'}, 'destination': {'code': 'LHR', 'country': 'GB', 'continent': 'EU'}, 'booking_date': dated('+0d'), 'date_mode': 'FIXED', 'date_from': dated('+14d'), 'date_to': dated('+14d'), 'wants_business': True, 'wants_checked_bag': True}
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, "001", RECORD)
