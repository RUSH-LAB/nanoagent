"""Use case 004 of miami-flight-policy: the student's scenario ibis-quarry."""

from booking import check_decision, dated, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Marcus Bell', 'traveller_title': 'Research Computing Analyst', 'university_role': 'STAFF', 'passenger': 'TRAVELLER', 'accompanies': '', 'companion_contribution': '', 'origin': 'MIA', 'destination': 'DEN', 'travel_date': dated("+35d"), 'return_date': '', 'booking_date': dated("+0d"), 'business_starts': dated("+36d") + " 09:00", 'purpose': 'Research computing workshop in Denver', 'purpose_kind': 'CONFERENCE', 'funding': 'Department operating budget', 'personal_days': '', 'requested_cabin': 'PREMIUM_ECONOMY', 'requested_routing': 'ANY', 'requested_airline': '', 'desired_departure': '', 'stated_reason': '', 'abroad_approvals_on_file': False, 'sign_offs': [{'role': 'SUPERVISOR', 'name': 'Angela Pruitt', 'subject': 'TRIP', 'covers': "Approves the traveller's trip in advance, as supervisor"}, {'role': 'VICE_PRESIDENT', 'name': 'VP Robert Lin', 'subject': 'TRIP', 'covers': "Approves the traveller's trip in advance, as vice president"}]}
# What the message says that the Trip has no field for (the student's answer_key_inputs).
HIDDEN = {}
EXPECTED, ACCEPTED = decide("004", RECORD, HIDDEN)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
