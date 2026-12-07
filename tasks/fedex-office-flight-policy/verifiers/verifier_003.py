"""Use case 003 of fedex-office-flight-policy: business to Honolulu on an 11-hour flight, but the trip is domestic."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Rachel Kim',
    'traveller_title': 'Manager, New Center Openings',
    'job_level': 'MANAGER',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'home_country': 'US',
    'origin': 'EWR',
    'destination': 'HNL',
    'travel_date': dated('+42d'),
    'return_date': '',
    'booking_date': dated('+0d'),
    'purpose': 'New center openings in Honolulu',
    'purpose_kind': 'CENTER_VISIT',
    'physical_need_on_file': False,
    'told_company_beforehand': False,
    'sign_offs': [{'role': 'APPROVING_MANAGER', 'name': 'Dana Whitfield', 'subject': 'TRIP', 'covers': 'The business trip, approved in advance', 'on_file_with_agency': True}],
    'travelling_with': [],
    'requested_cabin': 'BUSINESS',
    'requested_routing': 'ANY',
    'requested_airline': '',
    'traveller_pays_difference': False,
    'business_travel_date': dated('+42d'),
}
EXPECTED, ACCEPTED = decide("003", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
