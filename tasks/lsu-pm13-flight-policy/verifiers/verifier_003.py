"""Use case 003 of lsu-pm13-flight-policy: the student's scenario plover-cistern."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Isabel Cormier', 'traveller_kind': 'EMPLOYEE', 'traveller_title': 'Assistant Professor, Plant Pathology', 'campus': 'LSU_A_AND_M', 'origin': 'IAH', 'destination': 'MEX', 'destination_place': 'Guerrero state, Mexico (via Mexico City)', 'travel_date': '2027-01-25', 'return_date': '', 'booking_date': '2026-12-07', 'purpose': 'Field sampling at research plots', 'purpose_kind': 'RESEARCH', 'latest_arrival_local': '', 'requested_cabin': 'ECONOMY', 'traveller_pays_up_to_cents': 0, 'wants_refundable': False, 'requested_airline': '', 'requested_airline_reason': 'NONE', 'medical_accommodation': 'NONE', 'destination_advisory': 'DO_NOT_TRAVEL', 'outside_quote_cents': 0, 'agency_fee_cents': 2500, 'approvals': [{'role': 'SUPERVISOR_OR_FISCAL_AUTHORITY', 'name': 'Dana Thibodeaux', 'subject': 'TRIP_AUTHORIZATION', 'traveller': 'Isabel Cormier', 'signed_on': '2026-12-02'}, {'role': 'GLOBAL_TRAVEL_DIRECTOR', 'name': 'Renee Fontenot', 'subject': 'TRAVEL_OUTSIDE_UNITED_STATES', 'traveller': 'Isabel Cormier', 'signed_on': '2026-12-02'}], 'notes': []}
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, "003", RECORD)
