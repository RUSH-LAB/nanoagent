"""Use case 002 of fedex-office-flight-policy: a nonstop preferred, but a connection saves more than $150 and lands within two hours."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Andre Wallace',
    'traveller_title': 'District Manager, Mountain District',
    'job_level': 'MANAGER',
    'passenger': 'EMPLOYEE',
    'accompanies': '',
    'home_country': 'US',
    'origin': 'CLT',
    'destination': 'DEN',
    'travel_date': dated('+35d'),
    'return_date': '',
    'booking_date': dated('+0d'),
    'purpose': 'Mountain district center visits',
    'purpose_kind': 'CENTER_VISIT',
    'physical_need_on_file': False,
    'told_company_beforehand': False,
    'sign_offs': [{'role': 'APPROVING_MANAGER', 'name': 'Dana Whitfield', 'subject': 'TRIP', 'covers': 'The business trip, approved in advance', 'on_file_with_agency': True}],
    'travelling_with': [],
    'requested_cabin': 'ECONOMY',
    'requested_routing': 'NONSTOP',
    'requested_airline': '',
    'traveller_pays_difference': False,
    'business_travel_date': dated('+35d'),
}
EXPECTED, ACCEPTED = decide("002", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
