"""Use case 002 of uiowa-flight-policy (the student's scenario thyme-ledger): the ticket goes to Los Angeles for a conference in Las Vegas: a personal leg."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Sofia Mendes',
    'traveller_title': 'Assistant Professor of Statistics',
    'origin': 'ORD',
    'destination': 'LAX',
    'travel_date': '2027-02-20',
    'booking_date': '2027-01-06',
    'purpose': 'Data science conference in Las Vegas',
    'business_destination': 'LAS',
    'business_dates': '2027-02-22 to 2027-02-24',
    'personal_plans': 'Two days with her sister in Los Angeles before driving to the Las Vegas conference',
    'must_arrive_by': '',
    'requested_cabin': 'ECONOMY',
    'requested_airline': '',
    'upgrade_plan': '',
    'medical_documentation': '',
    'travel_agreement': '',
    'sign_offs': [{'role': 'DEPARTMENT_CHAIR', 'name': 'Raj Patel', 'subject': 'TRIP', 'covers': "The trip, approved in the University's workflow", 'given': True}],
}
EXPECTED, ACCEPTED = decide("002", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
