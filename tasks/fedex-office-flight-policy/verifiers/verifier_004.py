"""Use case 004 of fedex-office-flight-policy: a director asks for first beside a VP who may fly first."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Daniel Ortiz',
    'traveller_title': 'Director, Enterprise Sales',
    'job_level': 'DIRECTOR',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'home_country': 'US',
    'origin': 'IAH',
    'destination': 'SFO',
    'travel_date': dated('+30d'),
    'return_date': '',
    'booking_date': dated('+0d'),
    'purpose': 'Enterprise client pitch in San Francisco',
    'purpose_kind': 'CUSTOMER_VISIT',
    'physical_need_on_file': False,
    'told_company_beforehand': False,
    'sign_offs': [{'role': 'APPROVING_MANAGER', 'name': 'Dana Whitfield', 'subject': 'TRIP', 'covers': 'The business trip, approved in advance', 'on_file_with_agency': True}],
    'travelling_with': [{'name': 'Karen Liu', 'title': 'Vice President, Enterprise Sales', 'job_level': 'VICE_PRESIDENT', 'flight_number': 'UA 833', 'date': dated('+30d'), 'cabin': 'FIRST'}],
    'requested_cabin': 'FIRST',
    'requested_routing': 'ANY',
    'requested_airline': '',
    'traveller_pays_difference': False,
    'business_travel_date': dated('+30d'),
}
EXPECTED, ACCEPTED = decide("004", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
