"""Use case 002 of oas-flight-policy: the student's scenario guava-ledge."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Daniel Achterberg', 'traveller_title': 'Program Officer', 'position': 'STAFF_MEMBER', 'works_for': 'Inter-American Committee against Terrorism, Secretariat for Multidimensional Security', 'origin': 'IAD', 'destination': 'LAX', 'travel_date': '2027-03-15', 'business_travel_date': '2027-03-15', 'return_date': '', 'booking_date': '2027-01-25', 'work_starts': '2027-03-16 09:00', 'purpose': 'Inter-American cybersecurity forum in Los Angeles', 'purpose_kind': 'CONFERENCE', 'requested_cabin': 'ECONOMY', 'requested_routing': 'NONSTOP', 'requested_airline': '', 'requested_refundable': False, 'traveller_pays_difference': False, 'checked_bag_fees': '', 'ticket_from_others': '', 'ticket_from_others_suffices': False, 'sign_offs': [{'role': 'SECRETARY', 'name': 'Farah Mendoza-Lyle', 'subject': 'TRAVEL_AUTHORIZATION', 'cabin': 'NONE', 'signed_on': '2027-01-20', 'covers': 'Individual Travel Request/Authorization Form for this trip, approved'}]}
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
