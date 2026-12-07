"""Use case 001 of oas-flight-policy: the student's scenario condor-flats."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Gabriel Monteiro', 'traveller_title': 'Director, Department of Economic Development', 'position': 'DIRECTOR', 'works_for': 'Department of Economic Development, Executive Secretariat for Integral Development', 'origin': 'IAD', 'destination': 'GRU', 'travel_date': '2027-04-12', 'business_travel_date': '2027-04-12', 'return_date': '', 'booking_date': '2027-02-22', 'work_starts': '2027-04-13 14:00', 'purpose': 'Trade-facilitation workshop in Sao Paulo', 'purpose_kind': 'CONFERENCE', 'requested_cabin': 'BUSINESS', 'requested_routing': 'ANY', 'requested_airline': '', 'requested_refundable': False, 'traveller_pays_difference': False, 'checked_bag_fees': '', 'ticket_from_others': '', 'ticket_from_others_suffices': False, 'sign_offs': [{'role': 'SECRETARY', 'name': 'Kim Osei-Barrow', 'subject': 'TRAVEL_AUTHORIZATION', 'cabin': 'NONE', 'signed_on': '2027-02-19', 'covers': 'Individual Travel Request/Authorization Form for this trip, approved'}]}
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, "001", RECORD)
