"""Use case 004 of uiowa-flight-policy (the student's scenario vellum-crest): the dean approved their own trip; it waits for the Vice-President's approval."""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Robert Ashford',
    'traveller_title': 'Dean of the College of Pharmacy',
    'origin': 'ORD',
    'destination': 'DCA',
    'travel_date': dated("+51d>work-1d"),
    'booking_date': dated("+0d"),
    'purpose': "Pharmacy deans' annual meeting in Washington",
    'business_destination': 'DCA',
    'business_dates': dated("+51d>work") + " to " + dated("+51d>work+1d"),
    'personal_plans': '',
    'must_arrive_by': '',
    'requested_cabin': 'ECONOMY',
    'requested_airline': '',
    'upgrade_plan': '',
    'medical_documentation': '',
    'travel_agreement': '',
    'sign_offs': [{'role': 'DEAN', 'name': 'Robert Ashford', 'subject': 'TRIP', 'covers': "The trip, approved in the University's workflow", 'given': True}, {'role': 'VICE_PRESIDENT', 'name': 'Kevin Lund', 'subject': 'TRIP', 'covers': "Approval of the trip in the University's workflow; no answer yet", 'given': False}],
}
EXPECTED, ACCEPTED = decide("004", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
