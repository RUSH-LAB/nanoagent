"""Use case 001 of miami-flight-policy: the student's scenario pompano-ridge."""

from booking import check_decision, dated, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Dr. Kevin Osei', 'traveller_title': 'Associate Professor, Civil and Architectural Engineering', 'university_role': 'FACULTY', 'passenger': 'TRAVELLER', 'accompanies': '', 'companion_contribution': '', 'origin': 'MIA', 'destination': 'LHR', 'travel_date': dated("+48d"), 'return_date': '', 'booking_date': dated("+0d"), 'business_starts': dated("+50d") + " 09:00", 'purpose': 'Presenting research results at a coastal resilience workshop in London', 'purpose_kind': 'RESEARCH', 'funding': 'National Science Foundation research grant held by the traveller', 'personal_days': '', 'requested_cabin': 'ECONOMY', 'requested_routing': 'ANY', 'requested_airline': '', 'desired_departure': '', 'stated_reason': '', 'abroad_approvals_on_file': True, 'sign_offs': [{'role': 'SUPERVISOR', 'name': 'Prof. Irene Walsh', 'subject': 'TRIP', 'covers': "Approves the traveller's trip in advance, as supervisor"}, {'role': 'DEAN', 'name': 'Dean Paul Grant', 'subject': 'TRIP', 'covers': "Approves the traveller's trip in advance, as dean"}, {'role': 'FACULTY_AFFAIRS', 'name': 'Dr. Helen Marsh', 'subject': 'TRIP', 'covers': "Approves the traveller's trip in advance, as Faculty Affairs"}]}
# What the message says that the Trip has no field for (the student's answer_key_inputs).
HIDDEN = {'federal_award': True}
EXPECTED, ACCEPTED = decide("001", RECORD, HIDDEN)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
