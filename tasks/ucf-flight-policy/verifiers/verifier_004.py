"""Use case 004 of ucf-flight-policy: the student's scenario cypress-lark."""

from booking import check_decision, dated, decide, spoken

# The Trip the coordinator's message states, its dates counted from the booking day (the run's date); the fields it
# does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Derek Olsen', 'traveller_title': 'Lecturer', 'passenger': 'UCF_EMPLOYEE', 'accompanies': '', 'department': 'Department of Civil, Environmental and Construction Engineering', 'headquarters': 'UCF main campus, Orlando, FL', 'origin': 'MCO', 'destination': 'SAN', 'leg': 'OUTBOUND', 'travel_date': dated('+14d'), 'fallback_date': dated('+16d'), 'trip_end_date': dated('+19d'), 'days_away': 6, 'booking_date': dated('+0d'), 'purpose': 'Coastal engineering conference, San Diego, ' + spoken('+17d', '%B %-d') + '-' + spoken('+18d', '%-d'), 'purpose_kind': 'CONFERENCE', 'schedule': [{'starts_local': dated('+17d') + ' 08:30', 'ends_local': dated('+17d') + ' 17:00', 'what': 'Conference, day one'}, {'starts_local': dated('+18d') + ' 08:30', 'ends_local': dated('+18d') + ' 15:00', 'what': 'Conference, day two'}], 'must_arrive_by': '', 'funding': 'DEPARTMENT_FUNDS', 'sponsor': '', 'worktags': [], 'requested_cabin': 'ECONOMY', 'refundable_requested': False, 'airline_disruption': '', 'airline_credits': [], 'approvals': [{'approver_name': 'Lorraine Feeney', 'approver_title': 'Cost Center Manager, College of Engineering and Computer Science', 'role': 'COST_CENTER_MANAGER', 'subject': 'SPEND_AUTHORIZATION', 'status': 'APPROVED', 'wording': 'Approved: the Spend Authorization for this trip.', 'given_on': dated('-7d')}], 'notes': [spoken('+14d', '%A %B %-d') + ' to ' + spoken('+16d', '%A %B %-d') + ' are personal days with family in San Diego.', 'No flight leaving Orlando on ' + spoken('+17d', '%A %B %-d') + ' lands in San Diego before the conference opens.']}
# What the message says that the Trip has no field for (the student's answer_key_inputs).
HIDDEN = {}
EXPECTED, ACCEPTED = decide("004", RECORD, HIDDEN)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
