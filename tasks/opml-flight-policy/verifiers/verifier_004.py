"""Use case 004 of opml-flight-policy (the student's scenario bracken-tarn): a subcontractor whose contract ends before the trip does."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Iain Ross',
    'traveller_title': 'Independent evaluation consultant',
    'passenger': 'SUBCONTRACTOR',
    'seniority': 'STAFF',
    'home_airport': 'EDI',
    'workplace_airport': 'EDI',
    'origin': 'EDI',
    'destination': 'NBO',
    'travel_date': '2026-12-28',
    'trip_end': '2027-01-08',
    'request_submitted': '2026-11-30',
    'booking_date': '2026-12-02',
    'travel_kind': 'PROJECT',
    'funder': 'FCDO',
    'contract_cabin': 'ECONOMY',
    'contract_end': '2026-12-31',
    'purpose': 'Endline evaluation fieldwork for an FCDO-funded water programme',
    'purpose_kind': 'PROJECT_WORK',
    'requested_cabin': 'ECONOMY',
    'wants_nonstop': False,
    'fare_budget_cents': 0,
    'rail_fare_cents': 0,
    'rail_arrival': '',
    'sign_offs': [{'role': 'PROJECT_MANAGER', 'name': 'Helen Achterberg', 'subject': 'TRIP', 'cabin': 'NONE'}],
    'notes': ["In OPM's booking tool, an economy fare marked refundable (changed or refunded without a fee) is the fare OPM's travel service providers sell as flexible economy; an economy fare that is not refundable is a restricted saver fare.", 'No extension or renewal of this subcontract is pending or planned.'],
}
EXPECTED, ACCEPTED = decide("004", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
