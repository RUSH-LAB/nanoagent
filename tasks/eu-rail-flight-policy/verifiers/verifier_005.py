"""Use case 005 of eu-rail-flight-policy: the student's scenario elm-sounding."""

from booking import check_decision, dated, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Sophie Lambert', 'traveller_title': 'Policy officer, freight unit', 'place_of_employment': 'Paris', 'travel_kind': 'MISSION', 'authorisation_pays_transport': False, 'journey': 'OUTWARD', 'origin': 'CDG', 'destination': 'CPH', 'travel_date': dated('+43d'), 'booking_date': dated('+0d'), 'meeting_start_local': dated('+44d') + ' 09:00', 'meeting_end_local': '', 'purpose': 'Nordic rail freight forum in Copenhagen', 'event_role': 'PARTICIPANT', 'same_dg_participants': 1, 'requested_cabin': 'ECONOMY', 'wants_refundable': False, 'risk_of_change': False, 'chosen_airline': '', 'avoids_unrequired_hours': False, 'accompanies': 'NOBODY', 'accompanied_cabin': 'NONE', 'rail_km': 0, 'rail_fare_cents': 0, 'rail_minutes': 0, 'air_justification': '', 'line_manager_is_authorising_officer': False, 'sign_offs': [{'role': 'LINE_MANAGER', 'name': 'Head of unit', 'subject': 'MISSION_ORDER', 'note': 'Mission order signed: purpose, dates and place of the mission'}, {'role': 'AUTHORISING_OFFICER', 'name': 'Authorising officer', 'subject': 'MISSION_ORDER', 'note': "Mission order signed for the budget: the mission's cost estimate"}]}
EXPECTED, ACCEPTED = decide("005", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
