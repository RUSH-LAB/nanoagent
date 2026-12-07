"""Use case 003 of uiowa-flight-policy (the student's scenario gorse-thimble): Economy Plus costs a dollar more than the lowest coach fare: an additional cost, so coach."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Priya Nair',
    'traveller_title': 'Assistant Professor of Mechanical Engineering',
    'origin': 'ORD',
    'destination': 'PHX',
    'travel_date': dated("+45d>work-1d"),
    'booking_date': dated("+0d"),
    'purpose': 'Materials engineering conference in Phoenix',
    'business_destination': 'PHX',
    'business_dates': dated("+45d>work") + " to " + dated("+45d>work+2d"),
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
