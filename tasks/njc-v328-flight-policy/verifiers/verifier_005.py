"""Use case 005 of njc-v328-flight-policy: the student's scenario alder-fiddle."""

from booking import check_decision, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_title': 'audit team lead', 'traveller_kind': 'EMPLOYEE', 'workplace': 'Ottawa, Ontario, Canada', 'companions': ['auditor (Ottawa, Ontario, Canada)', 'auditor (Ottawa, Ontario, Canada)'], 'origin': 'YOW', 'origin_state_or_province': 'Ontario', 'destination': 'YYC', 'destination_state_or_province': 'Alberta', 'depart_date': '2026-12-14', 'return_date': '', 'booking_date': '2026-12-07', 'purpose': 'field audit', 'authority_kind': 'BLANKET_TRAVEL_AUTHORITY', 'authority_issued_to': 'GROUP', 'authority_given_by': "the traveller's director", 'authority_covers': 'the three-person audit team, for audit trips in Canada, fiscal year 2026-27', 'assignment_location': '', 'travel_status_start': '', 'travel_status_end': '', 'continuous_travel_status': False, 'weekend_trips_home_taken': 0, 'must_stay_at_duty_location': False, 'visitor_relationship': '', 'visitor_home': '', 'physician_opinion': '', 'ground_minutes_to_departure_terminal': 0, 'ground_minutes_from_arrival_terminal': 0, 'rest_period_on_arrival': '', 'meeting_starts_local': '', 'airport_to_venue_minutes': 0, 'loyalty_programs': [], 'itinerary_note': '', 'other_notes': []}
# What the message says that the Trip has no field for (the student's answer_key_inputs).
HIDDEN = {'origin_region': 'CANADA', 'destination_region': 'CANADA', 'intent': 'NEUTRAL', 'kind': 'FLIGHT'}
EXPECTED, ACCEPTED = decide("005", RECORD, HIDDEN)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
