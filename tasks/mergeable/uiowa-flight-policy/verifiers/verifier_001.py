"""Use case 001 of uiowa-flight-policy (the student's scenario iris-mortar): business class signed off by the department chair, not the Travel department, so coach."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Daniel Kim',
    'traveller_title': 'Professor of Physics',
    'origin': 'ORD',
    'destination': 'NRT',
    'travel_date': dated("+44d>work-2d"),
    'booking_date': dated("+0d"),
    'purpose': 'Neutrino physics workshop in Tokyo',
    'business_destination': 'NRT',
    'business_dates': dated("+44d>work") + " to " + dated("+44d>work+2d"),
    'personal_plans': '',
    'must_arrive_by': '',
    'requested_cabin': 'BUSINESS',
    'requested_airline': '',
    'upgrade_plan': '',
    'medical_documentation': '',
    'travel_agreement': '',
    'sign_offs': [{'role': 'DEAN', 'name': 'Carla Ruiz', 'subject': 'TRIP', 'covers': "The trip, approved in the University's workflow", 'given': True}, {'role': 'DEPARTMENT_CHAIR', 'name': 'Alan Wu', 'subject': 'CABIN', 'covers': 'Business class approved in advance for this trip', 'given': True}],
}
EXPECTED, ACCEPTED = decide("001", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
