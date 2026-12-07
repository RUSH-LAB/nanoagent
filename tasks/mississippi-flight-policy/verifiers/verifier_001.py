"""Use case 001 of mississippi-flight-policy: the student's scenario alder-shoal."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Olivia Brandon', 'traveller_title': 'Public Utilities Staff Attorney', 'passenger': 'STATE_EMPLOYEE', 'board_allowance_instead_of_salary': False, 'accompanies': '', 'agency': 'Public Utilities Staff, southwest office', 'duty_station': 'Gloster, MS', 'local_airport': 'BTR', 'origin': 'BTR', 'destination': 'ATL', 'travel_date': '2027-03-03', 'must_land_by': '2027-03-03 11:30', 'other_origin': '', 'other_origin_added_cents': 0, 'other_date': '', 'other_date_kind': 'NONE', 'other_date_added_cents': 0, 'leave_approved': False, 'booking_date': '2027-02-10', 'purpose': 'Testifying at a federal regulatory hearing in Atlanta', 'purpose_kind': 'HEARING', 'requested_cabin': 'ECONOMY', 'wants_nonstop': False, 'free_ticket_coupon': '', 'travel_advance_cents': 0, 'sign_offs': [{'role': 'DEPARTMENT_HEAD', 'name': 'Executive Director, Public Utilities Staff', 'subject': 'ATTENDANCE', 'covers': 'THE_TRIP'}], 'awaiting': ''}
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, "001", RECORD)
