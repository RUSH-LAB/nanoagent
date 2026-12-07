"""Use case 001 of uiowa-flight-policy (the student's scenario iris-mortar): business class signed off by the department chair, not the Travel department, so coach."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Daniel Kim',
    'traveller_title': 'Professor of Physics',
    'origin': 'ORD',
    'destination': 'NRT',
    'travel_date': '2027-03-08',
    'booking_date': '2027-01-25',
    'purpose': 'Neutrino physics workshop in Tokyo',
    'business_destination': 'NRT',
    'business_dates': '2027-03-10 to 2027-03-12',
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
