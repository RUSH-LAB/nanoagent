"""Use case 002 of oas-flight-policy: the student's scenario guava-ledge."""

from booking import check_answer, dated, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Daniel Achterberg', 'traveller_title': 'Program Officer', 'position': 'STAFF_MEMBER', 'works_for': 'Inter-American Committee against Terrorism, Secretariat for Multidimensional Security', 'origin': 'IAD', 'destination': 'LAX', 'travel_date': dated("+49d"), 'business_travel_date': dated("+49d"), 'return_date': '', 'booking_date': dated("+0d"), 'work_starts': dated("+50d") + " 09:00", 'purpose': 'Inter-American cybersecurity forum in Los Angeles', 'purpose_kind': 'CONFERENCE', 'requested_cabin': 'ECONOMY', 'requested_routing': 'NONSTOP', 'requested_airline': '', 'requested_refundable': False, 'traveller_pays_difference': False, 'checked_bag_fees': '', 'ticket_from_others': '', 'ticket_from_others_suffices': False, 'sign_offs': [{'role': 'SECRETARY', 'name': 'Farah Mendoza-Lyle', 'subject': 'TRAVEL_AUTHORIZATION', 'cabin': 'NONE', 'signed_on': dated("-5d"), 'covers': 'Individual Travel Request/Authorization Form for this trip, approved'}]}
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
