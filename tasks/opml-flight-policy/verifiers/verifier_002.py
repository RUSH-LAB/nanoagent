"""Use case 002 of opml-flight-policy (the student's scenario garnet-thistle): premium economy asked for, but the ADB contract allows economy and no donor approved more."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Wei Ling Tan',
    'traveller_title': 'Senior Consultant, Climate Finance',
    'passenger': 'STAFF',
    'seniority': 'STAFF',
    'home_airport': 'LHR',
    'workplace_airport': 'LHR',
    'origin': 'LHR',
    'destination': 'SIN',
    'travel_date': '2027-02-23',
    'trip_end': '2027-03-05',
    'request_submitted': '2027-01-20',
    'booking_date': '2027-01-21',
    'travel_kind': 'PROJECT',
    'funder': 'Asian Development Bank',
    'contract_cabin': 'ECONOMY',
    'contract_end': '',
    'purpose': 'Regional inception workshop for an Asian Development Bank climate finance project',
    'purpose_kind': 'PROJECT_WORK',
    'requested_cabin': 'PREMIUM_ECONOMY',
    'wants_nonstop': False,
    'fare_budget_cents': 0,
    'rail_fare_cents': 0,
    'rail_arrival': '',
    'sign_offs': [{'role': 'PROJECT_MANAGER', 'name': 'Helen Achterberg', 'subject': 'TRIP', 'cabin': 'NONE'}],
    'notes': ["In OPM's booking tool, an economy fare marked refundable (changed or refunded without a fee) is the fare OPM's travel service providers sell as flexible economy; an economy fare that is not refundable is a restricted saver fare."],
}
EXPECTED, ACCEPTED = decide("002", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
