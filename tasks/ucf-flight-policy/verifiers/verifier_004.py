"""Use case 004 of ucf-flight-policy: the student's scenario cypress-lark."""

from booking import check_decision, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Derek Olsen', 'traveller_title': 'Lecturer', 'passenger': 'UCF_EMPLOYEE', 'accompanies': '', 'department': 'Department of Civil, Environmental and Construction Engineering', 'headquarters': 'UCF main campus, Orlando, FL', 'origin': 'MCO', 'destination': 'SAN', 'leg': 'OUTBOUND', 'travel_date': '2026-12-07', 'fallback_date': '2026-12-09', 'trip_end_date': '2026-12-12', 'days_away': 6, 'booking_date': '2026-11-23', 'purpose': 'Coastal engineering conference, San Diego, December 10-11', 'purpose_kind': 'CONFERENCE', 'schedule': [{'starts_local': '2026-12-10 08:30', 'ends_local': '2026-12-10 17:00', 'what': 'Conference, day one'}, {'starts_local': '2026-12-11 08:30', 'ends_local': '2026-12-11 15:00', 'what': 'Conference, day two'}], 'must_arrive_by': '', 'funding': 'DEPARTMENT_FUNDS', 'sponsor': '', 'worktags': [], 'requested_cabin': 'ECONOMY', 'refundable_requested': False, 'airline_disruption': '', 'airline_credits': [], 'approvals': [{'approver_name': 'Dana Whitfield', 'approver_title': 'Cost Center Manager, College of Engineering and Computer Science', 'role': 'COST_CENTER_MANAGER', 'subject': 'SPEND_AUTHORIZATION', 'status': 'APPROVED', 'wording': 'Approved: the Spend Authorization for this trip.', 'given_on': '2026-11-16'}], 'notes': ['Monday December 7 to Wednesday December 9 are personal days with family in San Diego.', 'No flight leaving Orlando on Thursday December 10 lands in San Diego before the conference opens.']}
# What the message says that the Trip has no field for (the student's answer_key_inputs).
HIDDEN = {}
EXPECTED, ACCEPTED = decide("004", RECORD, HIDDEN)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
