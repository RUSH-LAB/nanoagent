"""Use case 003 of opml-flight-policy (the student's scenario pewter-rill): the nonstop asked for costs 915 pounds flexible, over the 900-pound budget."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Grace Mensah',
    'traveller_title': 'Senior Consultant, Public Financial Management',
    'passenger': 'STAFF',
    'seniority': 'STAFF',
    'home_airport': 'LHR',
    'workplace_airport': 'LHR',
    'origin': 'LHR',
    'destination': 'JNB',
    'travel_date': '2027-01-26',
    'trip_end': '2027-02-05',
    'request_submitted': '2026-12-21',
    'booking_date': '2026-12-22',
    'travel_kind': 'PROJECT',
    'funder': 'FCDO',
    'contract_cabin': 'ECONOMY',
    'contract_end': '',
    'purpose': 'Budget reform workshop with the Treasury for an FCDO-funded programme',
    'purpose_kind': 'PROJECT_WORK',
    'requested_cabin': 'ECONOMY',
    'wants_nonstop': True,
    'fare_budget_cents': 90000,
    'rail_fare_cents': 0,
    'rail_arrival': '',
    'sign_offs': [{'role': 'PROJECT_MANAGER', 'name': 'Helen Achterberg', 'subject': 'TRIP', 'cabin': 'NONE'}],
    'notes': ["In OPM's booking tool, an economy fare marked refundable (changed or refunded without a fee) is the fare OPM's travel service providers sell as flexible economy; an economy fare that is not refundable is a restricted saver fare."],
}
EXPECTED, ACCEPTED = decide("003", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
