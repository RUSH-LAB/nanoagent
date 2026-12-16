"""Use case 003 of fsd-africa-flight-policy: the CFO to London in business, with three ExCo members already on the cheaper nonstop."""

from booking import check_answer, expected, trip

# What the message says: Joseph Otieno, CFO, JG9, on the ExCo, to the donor meeting in London at 10:00 on
# 10 February, business; the CEO, the Director Corporate Services and the Director of Strategy (three ExCo
# members) are booked on KQ 100 leaving 23:40 on 8 February.
RECORD = trip("Joseph Otieno", "Chief Financial Officer", "NBO", "LHR", "2027-02-08", "2027-02-10 10:00",
              "Donor meeting in London", "PARTNER_MEETING", cabin="BUSINESS", job_grade=9,
              exco_or_board_member=True, colleagues_booked=[("Kenya Airways", "2027-02-08 23:40", 3)])
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, "003", RECORD)
