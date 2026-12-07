"""Use case 003 of mississippi-flight-policy: the student's scenario pewter-fen."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {'traveller_name': 'Natalie Burkes', 'traveller_title': 'Immunization Program Manager', 'passenger': 'STATE_EMPLOYEE', 'board_allowance_instead_of_salary': False, 'accompanies': '', 'agency': 'Mississippi State Department of Health, Picayune district office', 'duty_station': 'Picayune, MS', 'local_airport': 'MSY', 'origin': 'MSY', 'destination': 'ATL', 'travel_date': '2027-01-06', 'must_land_by': '2027-01-06 14:00', 'other_origin': '', 'other_origin_added_cents': 0, 'other_date': '', 'other_date_kind': 'NONE', 'other_date_added_cents': 0, 'leave_approved': False, 'booking_date': '2026-12-16', 'purpose': "Quarterly coordination meeting with the CDC's state partnership office in Atlanta", 'purpose_kind': 'MEETING', 'requested_cabin': 'ECONOMY', 'wants_nonstop': False, 'free_ticket_coupon': 'A Delta free one-way economy ticket coupon from SkyMiles earned on state-paid trips; good on any Delta flight New Orleans-Atlanta; expires 2027-01-10; no other state trip is planned before then', 'travel_advance_cents': 0, 'sign_offs': [{'role': 'DEPARTMENT_HEAD', 'name': 'State Health Officer, Mississippi State Department of Health', 'subject': 'ATTENDANCE', 'covers': 'THE_TRIP'}], 'awaiting': ''}
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, "003", RECORD)
