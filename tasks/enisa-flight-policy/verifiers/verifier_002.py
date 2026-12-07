"""Use case 002 of enisa-flight-policy: business to Doha, but no single flight reaches 4 hours, out or back."""

from booking import check_decision, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {
    'traveller_name': 'Alberto Sanz',
    'traveller_title': 'Maritime Cybersecurity Expert',
    'passenger': 'STAFF_MEMBER',
    'accompanies': '',
    'place_of_employment': 'Madrid, Spain',
    'origin': 'MAD',
    'destination': 'DOH',
    'travel_date': '2026-12-02',
    'booking_date': '2026-11-24',
    'travel_kind': 'MISSION',
    'purpose': 'Port cybersecurity workshop, Doha, 3 December from 09:00',
    'must_land_by': '',
    'settledness': 'FIRM',
    'costs_met_by': 'AGENCY',
    'rail_km': 0,
    'rail_fare_cents': 0,
    'rail_minutes': 0,
    'planned_return': 'Doha to Madrid via Istanbul on 4 December, booked separately, scheduled at 235 and 230 minutes',
    'planned_return_minutes': [235, 230],
    'approvals': [{'signer_name': 'Javier Ortega', 'signer_title': 'Head of Unit', 'role': 'LINE_MANAGER', 'subject': 'MISSION_ORDER', 'outcome': 'GRANTED', 'wording': 'Mission order signed: Madrid to Doha, 2-4 December, by air.', 'given_on': '2026-11-20'}, {'signer_name': 'Eleni Papadaki', 'signer_title': 'Head of Resources, authorising officer for commitments', 'role': 'AUTHORISING_OFFICER', 'subject': 'MISSION_ORDER', 'outcome': 'GRANTED', 'wording': 'Mission order signed: Madrid to Doha, 2-4 December, by air.', 'given_on': '2026-11-20'}],
    'notes': ['No train route links Madrid and Doha.'],
    'requested_cabin': 'BUSINESS',
    'wants_changeable_fare': False,
    'prefers_nonstop': False,
}
EXPECTED, ACCEPTED = decide("002", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
