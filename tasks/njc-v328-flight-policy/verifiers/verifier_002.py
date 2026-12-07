"""Use case 002 of njc-v328-flight-policy: the student's scenario delta-moss."""

from booking import check_decision, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_title': 'analyst', 'traveller_kind': 'EMPLOYEE', 'workplace': 'Ottawa, Ontario, Canada', 'companions': [], 'origin': 'YOW', 'origin_state_or_province': 'Ontario', 'destination': 'EDI', 'destination_state_or_province': '', 'depart_date': '2026-12-14', 'return_date': '', 'booking_date': '2026-12-03', 'purpose': 'Arctic Council working group', 'authority_kind': 'WRITTEN_TRIP_AUTHORITY', 'authority_issued_to': 'INDIVIDUAL', 'authority_given_by': "the traveller's director", 'authority_covers': '', 'assignment_location': '', 'travel_status_start': '', 'travel_status_end': '', 'continuous_travel_status': False, 'weekend_trips_home_taken': 0, 'must_stay_at_duty_location': False, 'visitor_relationship': '', 'visitor_home': '', 'physician_opinion': '', 'ground_minutes_to_departure_terminal': 45, 'ground_minutes_from_arrival_terminal': 30, 'rest_period_on_arrival': 'scheduled (first meeting the next afternoon)', 'meeting_starts_local': '', 'airport_to_venue_minutes': 0, 'loyalty_programs': [], 'itinerary_note': '', 'other_notes': []}
# What the message says that the Trip has no field for (the student's answer_key_inputs).
HIDDEN = {'origin_region': 'CANADA', 'destination_region': 'INTERNATIONAL', 'intent': 'BEST_ALLOWED', 'kind': 'FLIGHT'}
EXPECTED, ACCEPTED = decide("002", RECORD, HIDDEN)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
