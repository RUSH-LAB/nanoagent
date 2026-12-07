"""Use case 003 of uiowa-flight-policy (the student's scenario gorse-thimble): Economy Plus costs a dollar more than the lowest coach fare: an additional cost, so coach."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Priya Nair',
    'traveller_title': 'Assistant Professor of Mechanical Engineering',
    'origin': 'ORD',
    'destination': 'PHX',
    'travel_date': '2027-02-24',
    'booking_date': '2027-01-11',
    'purpose': 'Materials engineering conference in Phoenix',
    'business_destination': 'PHX',
    'business_dates': '2027-02-25 to 2027-02-27',
    'personal_plans': '',
    'must_arrive_by': '',
    'requested_cabin': 'PREMIUM_ECONOMY',
    'requested_airline': '',
    'upgrade_plan': '',
    'medical_documentation': '',
    'travel_agreement': '',
    'sign_offs': [{'role': 'DEPARTMENT_CHAIR', 'name': 'Raj Patel', 'subject': 'TRIP', 'covers': "The trip, approved in the University's workflow", 'given': True}],
}
EXPECTED, ACCEPTED = decide("003", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
