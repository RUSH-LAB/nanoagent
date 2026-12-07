"""Use case 005 of oas-flight-policy: the student's scenario wren-caldera."""

from booking import check_answer, dated, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Oscar Mejia-Ruiz', 'traveller_title': 'Legal Officer', 'position': 'STAFF_MEMBER', 'works_for': 'Department of Legal Cooperation, Secretariat for Legal Affairs', 'origin': 'IAD', 'destination': 'GRU', 'travel_date': dated("+49d"), 'business_travel_date': dated("+49d"), 'return_date': '', 'booking_date': dated("+0d"), 'work_starts': dated("+50d") + " 14:00", 'purpose': 'Anti-corruption follow-up meetings in Sao Paulo', 'purpose_kind': 'MEETING', 'requested_cabin': 'BUSINESS', 'requested_routing': 'ANY', 'requested_airline': '', 'requested_refundable': False, 'traveller_pays_difference': False, 'checked_bag_fees': '', 'ticket_from_others': '', 'ticket_from_others_suffices': False, 'sign_offs': [{'role': 'DIRECTOR', 'name': 'Ines Albornoz', 'subject': 'TRAVEL_AUTHORIZATION', 'cabin': 'NONE', 'signed_on': dated("-7d"), 'covers': 'Individual Travel Request/Authorization Form for this trip, approved'}, {'role': 'CHIEF_OF_STAFF', 'name': 'Mariano Ocampo', 'subject': 'PREMIUM_FARE_FORM', 'cabin': 'BUSINESS', 'signed_on': dated("-4d"), 'covers': 'Premium Fare Authorization Form: business class for this trip (medical certificate on file)'}]}
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, "005", RECORD)
