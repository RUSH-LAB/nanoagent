"""Use case 005 of ucf-flight-policy: the student's scenario teasel-pond."""

from booking import check_decision, dated, decide, spoken

# The Trip the coordinator's message states, its dates counted from the booking day (the run's date); the fields it
# does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Tomas Varga', 'traveller_title': 'Research Associate', 'passenger': 'UCF_EMPLOYEE', 'accompanies': '', 'department': 'Department of Mechanical and Aerospace Engineering', 'headquarters': 'UCF main campus, Orlando, FL', 'origin': 'MCO', 'destination': 'DTW', 'leg': 'OUTBOUND', 'travel_date': dated('+16d'), 'fallback_date': '', 'trip_end_date': dated('+18d'), 'days_away': 3, 'booking_date': dated('+0d'), 'purpose': 'Site visit at the automotive battery test lab, Detroit', 'purpose_kind': 'SITE_VISIT', 'schedule': [{'starts_local': dated('+17d') + ' 08:30', 'ends_local': dated('+17d') + ' 16:00', 'what': 'Site visit'}], 'must_arrive_by': '', 'funding': 'DEPARTMENT_FUNDS', 'sponsor': '', 'worktags': [], 'requested_cabin': 'ECONOMY', 'refundable_requested': False, 'airline_disruption': '', 'airline_credits': [{'airline': 'American Airlines', 'amount_cents': 6000, 'source': 'Cancelled ' + spoken('-1m', '%B') + ' trip, Orlando to Chicago (booked through Concur)'}], 'approvals': [{'approver_name': 'Lorraine Feeney', 'approver_title': 'Cost Center Manager, College of Engineering and Computer Science', 'role': 'COST_CENTER_MANAGER', 'subject': 'SPEND_AUTHORIZATION', 'status': 'APPROVED', 'wording': 'Approved: the Spend Authorization for this trip.', 'given_on': dated('-7d')}], 'notes': []}
# What the message says that the Trip has no field for (the student's answer_key_inputs).
HIDDEN = {}
EXPECTED, ACCEPTED = decide("005", RECORD, HIDDEN)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
