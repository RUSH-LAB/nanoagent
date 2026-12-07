"""Use case 004 of oas-flight-policy: the student's scenario urchin-bay."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Carlos Benitez', 'traveller_title': 'Senior Specialist, Department of Effective Public Management', 'position': 'STAFF_MEMBER', 'works_for': 'Department of Effective Public Management', 'origin': 'IAD', 'destination': 'SCL', 'travel_date': '2027-03-01', 'business_travel_date': '2027-03-01', 'return_date': '', 'booking_date': '2027-01-11', 'work_starts': '2027-03-05 09:00', 'purpose': 'OAS public-management workshop in Santiago on March 5', 'purpose_kind': 'CONFERENCE', 'requested_cabin': 'ECONOMY', 'requested_routing': 'ANY', 'requested_airline': '', 'requested_refundable': False, 'traveller_pays_difference': False, 'checked_bag_fees': '', 'ticket_from_others': 'Round trip Dulles - Santiago bought by the Inter-American Development Bank: out March 1, back March 6', 'ticket_from_others_suffices': True, 'sign_offs': [{'role': 'DIRECTOR', 'name': 'Ruth Kagame-Silva', 'subject': 'TRAVEL_AUTHORIZATION', 'cabin': 'NONE', 'signed_on': '2027-01-06', 'covers': 'Individual Travel Request/Authorization Form for this trip, approved'}]}
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
