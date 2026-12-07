"""Use case 004 of enisa-flight-policy: a changeable fare asked for on a mission whose dates are firm."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Lucía Romero',
    'traveller_title': 'Threat Analyst',
    'passenger': 'STAFF_MEMBER',
    'accompanies': '',
    'place_of_employment': 'Madrid, Spain',
    'origin': 'MAD',
    'destination': 'AMS',
    'travel_date': '2026-12-15',
    'booking_date': '2026-11-24',
    'travel_kind': 'MISSION',
    'purpose': 'Threat-landscape working meeting, Amsterdam, 16 December',
    'must_land_by': '',
    'settledness': 'FIRM',
    'costs_met_by': 'AGENCY',
    'rail_km': 1770,
    'rail_fare_cents': 36500,
    'rail_minutes': 690,
    'planned_return': 'Amsterdam to Madrid nonstop on 16 December',
    'planned_return_minutes': [140],
    'approvals': [{'signer_name': 'Javier Ortega', 'signer_title': 'Head of Unit', 'role': 'LINE_MANAGER', 'subject': 'MISSION_ORDER', 'outcome': 'GRANTED', 'wording': 'Mission order signed: Madrid to Amsterdam, 15-16 December, by air.', 'given_on': '2026-11-20'}, {'signer_name': 'Eleni Papadaki', 'signer_title': 'Head of Resources, authorising officer for commitments', 'role': 'AUTHORISING_OFFICER', 'subject': 'MISSION_ORDER', 'outcome': 'GRANTED', 'wording': 'Mission order signed: Madrid to Amsterdam, 15-16 December, by air.', 'given_on': '2026-11-20'}],
    'notes': ["The host has confirmed the meeting's date and programme."],
    'requested_cabin': 'ECONOMY',
    'wants_changeable_fare': True,
    'prefers_nonstop': False,
}
EXPECTED, ACCEPTED = decide("004", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
