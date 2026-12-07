"""Use case 003 of miami-flight-policy: the student's scenario thistle-pier."""

from booking import check_decision, dated, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Dr. Samuel Adeyemi', 'traveller_title': 'Assistant Professor, Political Science', 'university_role': 'FACULTY', 'passenger': 'TRAVELLER', 'accompanies': '', 'companion_contribution': '', 'origin': 'MIA', 'destination': 'IAD', 'travel_date': dated("+28d"), 'return_date': '', 'booking_date': dated("+0d"), 'business_starts': dated("+29d") + " 09:00", 'purpose': 'Research symposium at Georgetown University', 'purpose_kind': 'CONFERENCE', 'funding': 'Department operating budget', 'personal_days': '', 'requested_cabin': 'ECONOMY', 'requested_routing': 'ANY', 'requested_airline': '', 'desired_departure': '', 'stated_reason': '', 'abroad_approvals_on_file': False, 'sign_offs': []}
# What the message says that the Trip has no field for (the student's answer_key_inputs).
HIDDEN = {}
EXPECTED, ACCEPTED = decide("003", RECORD, HIDDEN)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
