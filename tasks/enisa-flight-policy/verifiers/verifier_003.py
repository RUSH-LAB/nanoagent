"""Use case 003 of enisa-flight-policy: Frankfurt to Munich: under 800 km by rail there and back, and the train is cheaper."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Sabine Krüger',
    'traveller_title': 'Standardisation Officer',
    'passenger': 'STAFF_MEMBER',
    'accompanies': '',
    'place_of_employment': 'Frankfurt am Main, Germany',
    'origin': 'FRA',
    'destination': 'MUC',
    'travel_date': '2026-12-09',
    'booking_date': '2026-11-24',
    'travel_kind': 'MISSION',
    'purpose': 'Standards committee meeting, Munich, 10 December from 09:30',
    'must_land_by': '',
    'settledness': 'FIRM',
    'costs_met_by': 'AGENCY',
    'rail_km': 395,
    'rail_fare_cents': 12900,
    'rail_minutes': 230,
    'planned_return': 'Munich to Frankfurt nonstop on 10 December',
    'planned_return_minutes': [60],
    'approvals': [{'signer_name': 'Petra Hoffmann', 'signer_title': 'Head of Unit', 'role': 'LINE_MANAGER', 'subject': 'MISSION_ORDER', 'outcome': 'GRANTED', 'wording': 'Mission order signed: Frankfurt to Munich, 9-10 December, means of transport as the guide allows.', 'given_on': '2026-11-20'}, {'signer_name': 'Eleni Papadaki', 'signer_title': 'Head of Resources, authorising officer for commitments', 'role': 'AUTHORISING_OFFICER', 'subject': 'MISSION_ORDER', 'outcome': 'GRANTED', 'wording': 'Mission order signed: Frankfurt to Munich, 9-10 December, means of transport as the guide allows.', 'given_on': '2026-11-20'}],
    'notes': ['Any train ticket for this mission is bought separately through the rail desk, not through this flight booking.'],
    'requested_cabin': 'ECONOMY',
    'wants_changeable_fare': False,
    'prefers_nonstop': False,
}
EXPECTED, ACCEPTED = decide("003", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
