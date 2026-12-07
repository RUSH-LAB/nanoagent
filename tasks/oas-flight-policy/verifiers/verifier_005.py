"""Use case 005 of oas-flight-policy: the student's scenario wren-caldera."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Oscar Mejia-Ruiz', 'traveller_title': 'Legal Officer', 'position': 'STAFF_MEMBER', 'works_for': 'Department of Legal Cooperation, Secretariat for Legal Affairs', 'origin': 'IAD', 'destination': 'GRU', 'travel_date': '2027-09-13', 'business_travel_date': '2027-09-13', 'return_date': '', 'booking_date': '2027-07-26', 'work_starts': '2027-09-14 14:00', 'purpose': 'Anti-corruption follow-up meetings in Sao Paulo', 'purpose_kind': 'MEETING', 'requested_cabin': 'BUSINESS', 'requested_routing': 'ANY', 'requested_airline': '', 'requested_refundable': False, 'traveller_pays_difference': False, 'checked_bag_fees': '', 'ticket_from_others': '', 'ticket_from_others_suffices': False, 'sign_offs': [{'role': 'DIRECTOR', 'name': 'Ines Albornoz', 'subject': 'TRAVEL_AUTHORIZATION', 'cabin': 'NONE', 'signed_on': '2027-07-19', 'covers': 'Individual Travel Request/Authorization Form for this trip, approved'}, {'role': 'CHIEF_OF_STAFF', 'name': 'Mariano Ocampo', 'subject': 'PREMIUM_FARE_FORM', 'cabin': 'BUSINESS', 'signed_on': '2027-07-22', 'covers': 'Premium Fare Authorization Form: business class for this trip (medical certificate on file)'}]}
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, "005", RECORD)
