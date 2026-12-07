"""Use case 001 of ucf-flight-policy: the student's scenario mallow-pike."""

from booking import check_decision, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Dr. Priyanka Shah', 'traveller_title': 'Associate Professor', 'passenger': 'UCF_EMPLOYEE', 'accompanies': '', 'department': 'Department of Mechanical and Aerospace Engineering', 'headquarters': 'UCF main campus, Orlando, FL', 'origin': 'MCO', 'destination': 'DCA', 'leg': 'OUTBOUND', 'travel_date': '2026-12-08', 'fallback_date': '', 'trip_end_date': '2026-12-09', 'days_away': 2, 'booking_date': '2026-12-08', 'purpose': 'Proposal review panel at the National Science Foundation, Alexandria, VA', 'purpose_kind': 'MEETING', 'schedule': [{'starts_local': '2026-12-08 13:00', 'ends_local': '2026-12-08 17:00', 'what': 'Review panel'}], 'must_arrive_by': '2026-12-08 12:15', 'funding': 'DEPARTMENT_FUNDS', 'sponsor': '', 'worktags': [], 'requested_cabin': 'ECONOMY', 'refundable_requested': False, 'airline_disruption': "Delta cancelled DL 1187, Orlando 06:00 to Washington National, on December 8. The traveller called Delta at 05:10: Delta's first open seat lands at 18:40, after the panel.", 'airline_credits': [], 'approvals': [{'approver_name': 'Dana Whitfield', 'approver_title': 'Cost Center Manager, College of Engineering and Computer Science', 'role': 'COST_CENTER_MANAGER', 'subject': 'SPEND_AUTHORIZATION', 'status': 'APPROVED', 'wording': 'Approved: the Spend Authorization for this trip.', 'given_on': '2026-11-16'}], 'notes': ['The panel venue is 30 minutes from Washington National.']}
# What the message says that the Trip has no field for (the student's answer_key_inputs).
HIDDEN = {}
EXPECTED, ACCEPTED = decide("001", RECORD, HIDDEN)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
