"""Use case 004 of mississippi-flight-policy: the student's scenario marigold-oar."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Dr. Raymond Pickens', 'traveller_title': 'Member, State Board of Health', 'passenger': 'BOARD_MEMBER', 'board_allowance_instead_of_salary': True, 'accompanies': '', 'agency': 'Mississippi State Board of Health', 'duty_station': 'Poplarville, MS', 'local_airport': 'MSY', 'origin': 'MSY', 'destination': 'IAD', 'travel_date': '2027-03-22', 'must_land_by': '2027-03-22 19:00', 'other_origin': '', 'other_origin_added_cents': 0, 'other_date': '', 'other_date_kind': 'NONE', 'other_date_added_cents': 0, 'leave_approved': False, 'booking_date': '2027-02-26', 'purpose': 'National association of state boards of health annual conference near Washington Dulles', 'purpose_kind': 'CONFERENCE', 'requested_cabin': 'ECONOMY', 'wants_nonstop': False, 'free_ticket_coupon': '', 'travel_advance_cents': 0, 'sign_offs': [{'role': 'DEPARTMENT_HEAD', 'name': 'State Health Officer, Mississippi State Department of Health', 'subject': 'ATTENDANCE', 'covers': 'THE_TRIP'}], 'awaiting': ''}
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
