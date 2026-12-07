"""Use case 001 of lsu-pm13-flight-policy: the student's scenario palmetto-gale."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Camille Doucet', 'traveller_kind': 'EMPLOYEE', 'traveller_title': 'Professor, Oceanography and Coastal Sciences', 'campus': 'LSU_A_AND_M', 'origin': 'IAH', 'destination': 'NRT', 'destination_place': 'Tokyo, Japan', 'travel_date': '2027-01-12', 'return_date': '', 'booking_date': '2026-12-02', 'purpose': 'Pacific Rim coastal hazards meeting', 'purpose_kind': 'CONFERENCE', 'latest_arrival_local': '', 'requested_cabin': 'BUSINESS', 'traveller_pays_up_to_cents': 0, 'wants_refundable': False, 'requested_airline': '', 'requested_airline_reason': 'NONE', 'medical_accommodation': 'NONE', 'destination_advisory': 'NONE', 'outside_quote_cents': 0, 'agency_fee_cents': 2500, 'approvals': [{'role': 'SUPERVISOR_OR_FISCAL_AUTHORITY', 'name': 'Dana Thibodeaux', 'subject': 'TRIP_AUTHORIZATION', 'traveller': 'Camille Doucet', 'signed_on': '2026-11-30'}, {'role': 'GLOBAL_TRAVEL_DIRECTOR', 'name': 'Renee Fontenot', 'subject': 'TRAVEL_OUTSIDE_UNITED_STATES', 'traveller': 'Camille Doucet', 'signed_on': '2026-11-30'}], 'notes': []}
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, "001", RECORD)
