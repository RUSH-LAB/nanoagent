"""Use case 001 of fedex-office-flight-policy: business to Dublin on flights of exactly 6 hours, which is not more than 6."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Siobhan Carter',
    'traveller_title': 'Senior Manager, Print Services',
    'job_level': 'SENIOR_MANAGER',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'home_country': 'US',
    'origin': 'BOS',
    'destination': 'DUB',
    'travel_date': dated('+42d'),
    'return_date': '',
    'booking_date': dated('+0d'),
    'purpose': 'Quarterly review with the Dublin print-services team',
    'purpose_kind': 'INTERNAL_MEETING',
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
EXPECTED, ACCEPTED = decide("001", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
