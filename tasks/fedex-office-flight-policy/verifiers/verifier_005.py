"""Use case 005 of fedex-office-flight-policy: business to Bogota where only the connection's flights added together pass 6 hours."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Camila Restrepo',
    'traveller_title': 'Senior Manager, Franchise Development',
    'job_level': 'SENIOR_MANAGER',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'home_country': 'US',
    'origin': 'DEN',
    'destination': 'BOG',
    'travel_date': dated('+35d'),
    'return_date': '',
    'booking_date': dated('+0d'),
    'purpose': 'Franchise launch in Bogota',
    'purpose_kind': 'CONFERENCE',
    'physical_need_on_file': False,
    'told_company_beforehand': False,
    'sign_offs': [{'role': 'APPROVING_MANAGER', 'name': 'Dana Whitfield', 'subject': 'TRIP', 'covers': 'The business trip, approved in advance', 'on_file_with_agency': True}],
    'travelling_with': [],
    'requested_cabin': 'BUSINESS',
    'requested_routing': 'ANY',
    'requested_airline': '',
    'traveller_pays_difference': False,
    'business_travel_date': dated('+35d'),
}
EXPECTED, ACCEPTED = decide("005", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
