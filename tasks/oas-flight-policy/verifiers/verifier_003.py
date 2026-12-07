"""Use case 003 of oas-flight-policy: the student's scenario ocelot-spire."""

from booking import check_answer, dated, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Simone Adeyemi', 'traveller_title': 'Trade Policy Advisor', 'position': 'STAFF_MEMBER', 'works_for': 'Department of Economic Development', 'origin': 'IAD', 'destination': 'LAX', 'travel_date': dated("+49d"), 'business_travel_date': dated("+49d"), 'return_date': '', 'booking_date': dated("+0d"), 'work_starts': dated("+50d") + " 09:00", 'purpose': 'Pacific trade forum in Los Angeles', 'purpose_kind': 'CONFERENCE', 'requested_cabin': 'FIRST', 'requested_routing': 'ANY', 'requested_airline': '', 'requested_refundable': False, 'traveller_pays_difference': False, 'checked_bag_fees': '', 'ticket_from_others': '', 'ticket_from_others_suffices': False, 'sign_offs': [{'role': 'DIRECTOR', 'name': 'Gabriel Monteiro', 'subject': 'TRAVEL_AUTHORIZATION', 'cabin': 'NONE', 'signed_on': dated("-5d"), 'covers': 'Individual Travel Request/Authorization Form for this trip, approved'}, {'role': 'SECRETARY_GENERAL', 'name': 'Ernesto Valdivia', 'subject': 'PREMIUM_FARE_FORM', 'cabin': 'BUSINESS', 'signed_on': dated("-3d"), 'covers': 'Premium Fare Authorization Form: business class for this trip (medical certificate on file)'}]}
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, "003", RECORD)
