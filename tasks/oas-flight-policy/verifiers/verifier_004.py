"""Use case 004 of oas-flight-policy: the student's scenario urchin-bay."""

from booking import check_answer, dated, expected
from rundate import render, today

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Carlos Benitez', 'traveller_title': 'Senior Specialist, Department of Effective Public Management', 'position': 'STAFF_MEMBER', 'works_for': 'Department of Effective Public Management', 'origin': 'IAD', 'destination': 'SCL', 'travel_date': dated("+49d"), 'business_travel_date': dated("+49d"), 'return_date': '', 'booking_date': dated("+0d"), 'work_starts': dated("+53d") + " 09:00", 'purpose': render('OAS public-management workshop in Santiago on {{+53d|%B %-d}}', today), 'purpose_kind': 'CONFERENCE', 'requested_cabin': 'ECONOMY', 'requested_routing': 'ANY', 'requested_airline': '', 'requested_refundable': False, 'traveller_pays_difference': False, 'checked_bag_fees': '', 'ticket_from_others': render('Round trip Dulles - Santiago bought by the Inter-American Development Bank: out {{+49d|%B %-d}}, back {{+54d|%B %-d}}', today), 'ticket_from_others_suffices': True, 'sign_offs': [{'role': 'DIRECTOR', 'name': 'Ruth Kagame-Silva', 'subject': 'TRAVEL_AUTHORIZATION', 'cabin': 'NONE', 'signed_on': dated("-5d"), 'covers': 'Individual Travel Request/Authorization Form for this trip, approved'}]}
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
