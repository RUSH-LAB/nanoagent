"""Use case 002 of lsu-pm13-flight-policy: the student's scenario sorrel-harbor."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Brenda Savoie', 'traveller_kind': 'EMPLOYEE', 'traveller_title': 'Regional Director, LSU AgCenter Extension', 'campus': 'LSU_A_AND_M', 'origin': 'IAH', 'destination': 'ATL', 'destination_place': 'Atlanta, Georgia', 'travel_date': '2026-12-04', 'return_date': '', 'booking_date': '2026-11-24', 'purpose': "Extension directors' meeting", 'purpose_kind': 'MEETING', 'latest_arrival_local': '', 'requested_cabin': 'ECONOMY', 'traveller_pays_up_to_cents': 0, 'wants_refundable': False, 'requested_airline': 'Delta Air Lines', 'requested_airline_reason': 'FREQUENT_FLYER_MILES', 'medical_accommodation': 'NONE', 'destination_advisory': 'NONE', 'outside_quote_cents': 0, 'agency_fee_cents': 2500, 'approvals': [{'role': 'SUPERVISOR_OR_FISCAL_AUTHORITY', 'name': 'Dana Thibodeaux', 'subject': 'TRIP_AUTHORIZATION', 'traveller': 'Brenda Savoie', 'signed_on': '2026-11-21'}], 'notes': []}
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
