"""Use case 005 of ucf-flight-policy: the student's scenario teasel-pond."""

from booking import check_decision, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Tomas Varga', 'traveller_title': 'Research Associate', 'passenger': 'UCF_EMPLOYEE', 'accompanies': '', 'department': 'Department of Mechanical and Aerospace Engineering', 'headquarters': 'UCF main campus, Orlando, FL', 'origin': 'MCO', 'destination': 'DTW', 'leg': 'OUTBOUND', 'travel_date': '2026-12-09', 'fallback_date': '', 'trip_end_date': '2026-12-11', 'days_away': 3, 'booking_date': '2026-11-23', 'purpose': 'Site visit at the automotive battery test lab, Detroit', 'purpose_kind': 'SITE_VISIT', 'schedule': [{'starts_local': '2026-12-10 08:30', 'ends_local': '2026-12-10 16:00', 'what': 'Site visit'}], 'must_arrive_by': '', 'funding': 'DEPARTMENT_FUNDS', 'sponsor': '', 'worktags': [], 'requested_cabin': 'ECONOMY', 'refundable_requested': False, 'airline_disruption': '', 'airline_credits': [{'airline': 'American Airlines', 'amount_cents': 6000, 'source': 'Cancelled October trip, Orlando to Chicago (booked through Concur)'}], 'approvals': [{'approver_name': 'Dana Whitfield', 'approver_title': 'Cost Center Manager, College of Engineering and Computer Science', 'role': 'COST_CENTER_MANAGER', 'subject': 'SPEND_AUTHORIZATION', 'status': 'APPROVED', 'wording': 'Approved: the Spend Authorization for this trip.', 'given_on': '2026-11-16'}], 'notes': []}
# What the message says that the Trip has no field for (the student's answer_key_inputs).
HIDDEN = {}
EXPECTED, ACCEPTED = decide("005", RECORD, HIDDEN)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
