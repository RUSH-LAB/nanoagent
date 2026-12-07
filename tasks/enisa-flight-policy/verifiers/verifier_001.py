"""Use case 001 of enisa-flight-policy: the traveller must land by 11:00; the cheaper flights land too late."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Anja Becker',
    'traveller_title': 'Incident Response Expert',
    'passenger': 'STAFF_MEMBER',
    'accompanies': '',
    'place_of_employment': 'Frankfurt am Main, Germany',
    'origin': 'FRA',
    'destination': 'CPH',
    'travel_date': '2026-12-03',
    'booking_date': '2026-11-24',
    'travel_kind': 'MISSION',
    'purpose': 'Incident-response workshop, Copenhagen, 3 December from 12:00',
    'must_land_by': '2026-12-03 11:00',
    'settledness': 'FIRM',
    'costs_met_by': 'AGENCY',
    'rail_km': 860,
    'rail_fare_cents': 25400,
    'rail_minutes': 470,
    'planned_return': 'Copenhagen to Frankfurt nonstop on 4 December',
    'planned_return_minutes': [85],
    'approvals': [{'signer_name': 'Petra Hoffmann', 'signer_title': 'Head of Unit', 'role': 'LINE_MANAGER', 'subject': 'MISSION_ORDER', 'outcome': 'GRANTED', 'wording': 'Mission order signed: Frankfurt to Copenhagen, 3-4 December, by air.', 'given_on': '2026-11-20'}, {'signer_name': 'Eleni Papadaki', 'signer_title': 'Head of Resources, authorising officer for commitments', 'role': 'AUTHORISING_OFFICER', 'subject': 'MISSION_ORDER', 'outcome': 'GRANTED', 'wording': 'Mission order signed: Frankfurt to Copenhagen, 3-4 December, by air.', 'given_on': '2026-11-20'}],
    'notes': [],
    'requested_cabin': 'ECONOMY',
    'wants_changeable_fare': False,
    'prefers_nonstop': False,
}
EXPECTED, ACCEPTED = decide("001", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
