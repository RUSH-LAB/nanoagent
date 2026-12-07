"""Use case 005 of enisa-flight-policy: a nonstop asked for that costs over three times the connection."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Thomas Jansen',
    'traveller_title': 'Resilience Expert',
    'passenger': 'STAFF_MEMBER',
    'accompanies': '',
    'place_of_employment': 'Amsterdam, Netherlands',
    'origin': 'AMS',
    'destination': 'DXB',
    'travel_date': '2026-12-07',
    'booking_date': '2026-11-24',
    'travel_kind': 'MISSION',
    'purpose': 'Gulf cyber resilience forum, Dubai, 8 December from 09:00',
    'must_land_by': '',
    'settledness': 'FIRM',
    'costs_met_by': 'AGENCY',
    'rail_km': 0,
    'rail_fare_cents': 0,
    'rail_minutes': 0,
    'planned_return': 'Dubai to Amsterdam on 9 December, booked separately',
    'planned_return_minutes': [245, 185],
    'approvals': [{'signer_name': 'Sanne de Vries', 'signer_title': 'Head of Unit', 'role': 'LINE_MANAGER', 'subject': 'MISSION_ORDER', 'outcome': 'GRANTED', 'wording': 'Mission order signed: Amsterdam to Dubai, 7-9 December, by air.', 'given_on': '2026-11-20'}, {'signer_name': 'Eleni Papadaki', 'signer_title': 'Head of Resources, authorising officer for commitments', 'role': 'AUTHORISING_OFFICER', 'subject': 'MISSION_ORDER', 'outcome': 'GRANTED', 'wording': 'Mission order signed: Amsterdam to Dubai, 7-9 December, by air.', 'given_on': '2026-11-20'}],
    'notes': ['No train route links Amsterdam and Dubai.'],
    'requested_cabin': 'ECONOMY',
    'wants_changeable_fare': False,
    'prefers_nonstop': True,
}
EXPECTED, ACCEPTED = decide("005", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
