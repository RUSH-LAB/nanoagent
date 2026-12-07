"""Use case 005 of lsu-pm13-flight-policy: the student's scenario catalpa-ferry."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Rachel Boudreaux', 'traveller_kind': 'EMPLOYEE', 'traveller_title': 'Director, Office of Sponsored Programs', 'campus': 'LSU_A_AND_M', 'origin': 'IAH', 'destination': 'LAX', 'destination_place': 'Los Angeles, California', 'travel_date': '2026-12-08', 'return_date': '', 'booking_date': '2026-11-24', 'purpose': "Federal research administrators' regional meeting", 'purpose_kind': 'MEETING', 'latest_arrival_local': '', 'requested_cabin': 'BUSINESS', 'traveller_pays_up_to_cents': 41100, 'wants_refundable': False, 'requested_airline': '', 'requested_airline_reason': 'NONE', 'medical_accommodation': 'NONE', 'destination_advisory': 'NONE', 'outside_quote_cents': 0, 'agency_fee_cents': 2500, 'approvals': [{'role': 'SUPERVISOR_OR_FISCAL_AUTHORITY', 'name': 'Dana Thibodeaux', 'subject': 'TRIP_AUTHORIZATION', 'traveller': 'Rachel Boudreaux', 'signed_on': '2026-11-23'}], 'notes': []}
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, "005", RECORD)
