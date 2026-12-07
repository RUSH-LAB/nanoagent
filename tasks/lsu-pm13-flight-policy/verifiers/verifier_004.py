"""Use case 004 of lsu-pm13-flight-policy: the student's scenario willet-copper."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Jennifer Dupuis', 'traveller_kind': 'SPOUSE_OF_EMPLOYEE', 'traveller_title': 'Spouse of Professor Paul Dupuis, Chemistry', 'campus': 'LSU_A_AND_M', 'origin': 'IAH', 'destination': 'SAN', 'destination_place': 'San Diego, California', 'travel_date': '2026-12-15', 'return_date': '', 'booking_date': '2026-11-30', 'purpose': 'Accompanying her husband to a conference', 'purpose_kind': 'ACCOMPANYING_TRAVELLER', 'latest_arrival_local': '', 'requested_cabin': 'ECONOMY', 'traveller_pays_up_to_cents': 0, 'wants_refundable': False, 'requested_airline': '', 'requested_airline_reason': 'NONE', 'medical_accommodation': 'NONE', 'destination_advisory': 'NONE', 'outside_quote_cents': 0, 'agency_fee_cents': 2500, 'approvals': [], 'notes': ["Professor Dupuis's own ticket is booked and his trip is authorized."]}
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
