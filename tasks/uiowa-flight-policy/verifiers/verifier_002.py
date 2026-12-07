"""Use case 002 of uiowa-flight-policy (the student's scenario thyme-ledger): the ticket goes to Los Angeles for a conference in Las Vegas: a personal leg."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Sofia Mendes',
    'traveller_title': 'Assistant Professor of Statistics',
    'origin': 'ORD',
    'destination': 'LAX',
    'travel_date': dated("+47d>work-2d"),
    'booking_date': dated("+0d"),
    'purpose': 'Data science conference in Las Vegas',
    'business_destination': 'LAS',
    'business_dates': dated("+47d>work") + " to " + dated("+47d>work+2d"),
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
