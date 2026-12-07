"""Use case 001 of opml-flight-policy (the student's scenario basalt-orrery): USAID funds the project, so only a US carrier; the cheapest flexible fare is Emirates'."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Daniel Price',
    'traveller_title': 'Senior Consultant, Nutrition (Washington DC office)',
    'passenger': 'STAFF',
    'seniority': 'STAFF',
    'home_airport': 'IAD',
    'workplace_airport': 'IAD',
    'origin': 'IAD',
    'destination': 'NBO',
    'travel_date': '2027-03-09',
    'trip_end': '2027-03-19',
    'request_submitted': '2027-02-08',
    'booking_date': '2027-02-10',
    'travel_kind': 'PROJECT',
    'funder': 'USAID',
    'contract_cabin': 'ECONOMY',
    'contract_end': '',
    'purpose': 'Mid-term review of a USAID-funded nutrition programme in Kenya',
    'purpose_kind': 'PROJECT_WORK',
    'requested_cabin': 'ECONOMY',
    'wants_nonstop': False,
    'fare_budget_cents': 0,
    'rail_fare_cents': 0,
    'rail_arrival': '',
    'sign_offs': [{'role': 'PROJECT_MANAGER', 'name': 'Helen Achterberg', 'subject': 'TRIP', 'cabin': 'NONE'}, {'role': 'CLIENT_OR_DONOR', 'name': "Prime contractor's agreement officer, in writing", 'subject': 'TRIP', 'cabin': 'NONE'}],
    'notes': ["In OPM's booking tool, an economy fare marked refundable (changed or refunded without a fee) is the fare OPM's travel service providers sell as flexible economy; an economy fare that is not refundable is a restricted saver fare."],
}
EXPECTED, ACCEPTED = decide("001", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
