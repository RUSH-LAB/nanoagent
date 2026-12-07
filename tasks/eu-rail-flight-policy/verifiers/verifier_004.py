"""Use case 004 of eu-rail-flight-policy: the student's scenario kestrel-mallow."""

from booking import check_decision, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Elodie Martin', 'traveller_title': 'Legal officer, legal affairs', 'place_of_employment': 'Paris', 'travel_kind': 'MISSION', 'authorisation_pays_transport': False, 'journey': 'RETURN', 'origin': 'MAD', 'destination': 'CDG', 'travel_date': '2026-12-11', 'booking_date': '2026-11-26', 'meeting_start_local': '', 'meeting_end_local': '2026-12-11 15:00', 'purpose': 'Return from the workshop in Madrid', 'event_role': 'PARTICIPANT', 'same_dg_participants': 1, 'requested_cabin': 'ECONOMY', 'wants_refundable': False, 'risk_of_change': False, 'chosen_airline': '', 'avoids_unrequired_hours': False, 'accompanies': 'NOBODY', 'accompanied_cabin': 'NONE', 'rail_km': 0, 'rail_fare_cents': 0, 'rail_minutes': 0, 'air_justification': '', 'line_manager_is_authorising_officer': False, 'sign_offs': [{'role': 'LINE_MANAGER', 'name': 'Head of unit', 'subject': 'MISSION_ORDER', 'note': 'Mission order signed: purpose, dates and place of the mission'}, {'role': 'AUTHORISING_OFFICER', 'name': 'Authorising officer', 'subject': 'MISSION_ORDER', 'note': "Mission order signed for the budget: the mission's cost estimate"}]}
EXPECTED, ACCEPTED = decide("004", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
