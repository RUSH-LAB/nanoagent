"""Use case 005 of mississippi-flight-policy: the student's scenario quartz-oriel."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Victor Lusk', 'traveller_title': 'Logistics Bureau Director', 'passenger': 'STATE_EMPLOYEE', 'board_allowance_instead_of_salary': False, 'accompanies': '', 'agency': 'Mississippi Emergency Management Agency, south region office', 'duty_station': 'Picayune, MS', 'local_airport': 'MSY', 'origin': 'MSY', 'destination': 'HNL', 'travel_date': '2027-04-26', 'must_land_by': '2027-04-26 20:00', 'other_origin': '', 'other_origin_added_cents': 0, 'other_date': '', 'other_date_kind': 'NONE', 'other_date_added_cents': 0, 'leave_approved': False, 'booking_date': '2027-03-29', 'purpose': 'Presenting at the Pacific emergency management conference in Honolulu', 'purpose_kind': 'CONFERENCE', 'requested_cabin': 'BUSINESS', 'wants_nonstop': False, 'free_ticket_coupon': '', 'travel_advance_cents': 0, 'sign_offs': [{'role': 'DEPARTMENT_HEAD', 'name': 'Executive Director, MEMA', 'subject': 'ATTENDANCE', 'covers': 'THE_TRIP'}, {'role': 'DFA', 'name': 'Department of Finance and Administration', 'subject': 'TRAVEL_AUTHORIZATION', 'covers': 'THE_TRIP'}, {'role': 'AGENCY_HEAD', 'name': 'Executive Director, MEMA', 'subject': 'EWAIVER_SIGNED', 'covers': 'BUSINESS_CLASS'}], 'awaiting': 'The eWaiver for business class, signed by the executive director, is with the State Travel Office for approval.'}
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, "005", RECORD)
