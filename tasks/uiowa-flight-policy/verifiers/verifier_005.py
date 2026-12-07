"""Use case 005 of uiowa-flight-policy (the student's scenario kelp-orrery): the cheapest coach fare lands at 12:05, after the noon deadline; the next cheapest lands in time."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Grace Liu',
    'traveller_title': 'Associate Professor of Public Health',
    'origin': 'ORD',
    'destination': 'BOS',
    'travel_date': '2027-01-13',
    'booking_date': '2026-12-03',
    'purpose': 'Presenting at the afternoon session of the New England public health forum',
    'business_destination': 'BOS',
    'business_dates': '2027-01-13 to 2027-01-14',
    'personal_plans': '',
    'must_arrive_by': '2027-01-13 12:00',
    'requested_cabin': 'ECONOMY',
    'requested_airline': '',
    'upgrade_plan': '',
    'medical_documentation': '',
    'travel_agreement': '',
    'sign_offs': [{'role': 'DEPARTMENT_CHAIR', 'name': 'Raj Patel', 'subject': 'TRIP', 'covers': "The trip, approved in the University's workflow", 'given': True}],
}
EXPECTED, ACCEPTED = decide("005", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
