"""Use case 003 of shipping-company-flight-booking: the trip as the message gives it."""

from booking import check_answer, expected

RECORD = {'traveller_name': 'Grant Whitfield', 'traveller_type': 'EMPLOYEE', 'origin': {'code': 'ORD', 'country': 'US', 'continent': 'NA'}, 'destination': {'code': 'LAX', 'country': 'US', 'continent': 'NA'}, 'booking_date': '2027-01-04', 'date_mode': 'FIXED', 'date_from': '2027-01-11', 'date_to': '2027-01-11', 'wants_business': True, 'wants_checked_bag': True}
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, "003", RECORD)
