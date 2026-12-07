"""Use case 002 of mississippi-flight-policy: the student's scenario lichen-spindle."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Tamika Rowe', 'traveller_title': 'Hydrologist II', 'passenger': 'STATE_EMPLOYEE', 'board_allowance_instead_of_salary': False, 'accompanies': '', 'agency': 'Department of Environmental Quality, Office of Land and Water (Picayune)', 'duty_station': 'Picayune, MS', 'local_airport': 'MSY', 'origin': 'MSY', 'destination': 'DEN', 'travel_date': '2027-01-27', 'must_land_by': '2027-01-27 15:00', 'other_origin': '', 'other_origin_added_cents': 0, 'other_date': '', 'other_date_kind': 'NONE', 'other_date_added_cents': 0, 'leave_approved': False, 'booking_date': '2027-01-04', 'purpose': 'Hydrology modelling training course in Denver', 'purpose_kind': 'TRAINING', 'requested_cabin': 'ECONOMY', 'wants_nonstop': True, 'free_ticket_coupon': '', 'travel_advance_cents': 0, 'sign_offs': [{'role': 'DEPARTMENT_HEAD', 'name': 'Executive Director, Department of Environmental Quality', 'subject': 'ATTENDANCE', 'covers': 'THE_TRIP'}], 'awaiting': ''}
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
