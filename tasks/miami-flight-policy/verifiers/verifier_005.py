"""Use case 005 of miami-flight-policy: the student's scenario kestrel-isle."""

from booking import check_decision, dated, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Dr. Sofia Alvarez', 'traveller_title': 'Professor, Public Health Sciences', 'university_role': 'FACULTY', 'passenger': 'TRAVELLER', 'accompanies': '', 'companion_contribution': '', 'origin': 'MIA', 'destination': 'LAX', 'travel_date': dated("+1d"), 'return_date': '', 'booking_date': dated("+0d"), 'business_starts': dated("+1d") + " 16:00", 'purpose': 'Proposal presentation to a foundation board in Los Angeles', 'purpose_kind': 'MEETING', 'funding': 'Department operating budget', 'personal_days': '', 'requested_cabin': 'BUSINESS', 'requested_routing': 'ANY', 'requested_airline': '', 'desired_departure': '', 'stated_reason': 'Economy is sold out on every flight that lands before my 4 pm presentation', 'abroad_approvals_on_file': False, 'sign_offs': [{'role': 'SUPERVISOR', 'name': 'Prof. Alan Brooks', 'subject': 'TRIP', 'covers': "Approves the traveller's trip in advance, as supervisor"}, {'role': 'DEAN', 'name': 'Dean Ruth Okafor', 'subject': 'TRIP', 'covers': "Approves the traveller's trip in advance, as dean"}, {'role': 'FACULTY_AFFAIRS', 'name': 'Dr. Helen Marsh', 'subject': 'TRIP', 'covers': "Approves the traveller's trip in advance, as Faculty Affairs"}]}
# What the message says that the Trip has no field for (the student's answer_key_inputs).
HIDDEN = {'reason_kind': 'economy_sold_out'}
EXPECTED, ACCEPTED = decide("005", RECORD, HIDDEN)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
