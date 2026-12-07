"""Use case 002 of miami-flight-policy: the student's scenario egret-sable."""

from booking import check_decision, dated, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {'traveller_name': 'Jordan Pierce', 'traveller_title': 'Program Manager, School of Nursing', 'university_role': 'STAFF', 'passenger': 'TRAVELLER', 'accompanies': '', 'companion_contribution': '', 'origin': 'MIA', 'destination': 'MSP', 'travel_date': dated("+28d"), 'return_date': '', 'booking_date': dated("+0d"), 'business_starts': dated("+29d") + " 09:00", 'purpose': 'Planning retreat with a partner nursing school in Minneapolis', 'purpose_kind': 'MEETING', 'funding': 'Department operating budget', 'personal_days': '', 'requested_cabin': 'ECONOMY', 'requested_routing': 'NONSTOP', 'requested_airline': '', 'desired_departure': '', 'stated_reason': '', 'abroad_approvals_on_file': False, 'sign_offs': [{'role': 'SUPERVISOR', 'name': 'Prof. Karen Liu', 'subject': 'TRIP', 'covers': "Approves the traveller's trip in advance, as supervisor"}, {'role': 'DEAN', 'name': 'Dean Ruth Okafor', 'subject': 'TRIP', 'covers': "Approves the traveller's trip in advance, as dean"}]}
# What the message says that the Trip has no field for (the student's answer_key_inputs).
HIDDEN = {}
EXPECTED, ACCEPTED = decide("002", RECORD, HIDDEN)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
