"""Use case 002 of shipping-company-flight-booking: the trip as the message gives it."""

from booking import check_answer, expected

RECORD = {'traveller_name': 'Lucia Herrera', 'traveller_type': 'EMPLOYEE', 'origin': {'code': 'MIA', 'country': 'US', 'continent': 'NA'}, 'destination': {'code': 'BOG', 'country': 'CO', 'continent': 'SA'}, 'booking_date': '2027-01-04', 'date_mode': 'FLEXIBLE', 'date_from': '2027-01-08', 'date_to': '2027-01-12', 'wants_business': True, 'wants_checked_bag': True}
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
