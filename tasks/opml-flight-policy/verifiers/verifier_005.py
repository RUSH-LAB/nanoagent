"""Use case 005 of opml-flight-policy (the student's scenario cobble-larch): the request went in exactly five days before the flight, which is in time."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Youssef Haddad',
    'traveller_title': 'Consultant, Social Policy',
    'passenger': 'STAFF',
    'seniority': 'STAFF',
    'home_airport': 'LHR',
    'workplace_airport': 'LHR',
    'origin': 'LHR',
    'destination': 'CAI',
    'travel_date': '2026-12-02',
    'trip_end': '2026-12-09',
    'request_submitted': '2026-11-27',
    'booking_date': '2026-11-30',
    'travel_kind': 'PROJECT',
    'funder': 'FCDO',
    'contract_cabin': 'ECONOMY',
    'contract_end': '',
    'purpose': 'Review mission for an FCDO-funded social protection programme',
    'purpose_kind': 'PROJECT_WORK',
    'requested_cabin': 'ECONOMY',
    'wants_nonstop': False,
    'fare_budget_cents': 0,
    'rail_fare_cents': 0,
    'rail_arrival': '',
    'sign_offs': [{'role': 'PROJECT_MANAGER', 'name': 'Helen Achterberg', 'subject': 'TRIP', 'cabin': 'NONE'}],
    'notes': ["In OPM's booking tool, an economy fare marked refundable (changed or refunded without a fee) is the fare OPM's travel service providers sell as flexible economy; an economy fare that is not refundable is a restricted saver fare.", 'The Project Manager approved the trip and its costs on 29 November.'],
}
EXPECTED, ACCEPTED = decide("005", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
