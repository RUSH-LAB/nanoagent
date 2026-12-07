"""Use case 001 of fsd-africa-flight-policy: a JG5 programme manager asks for business to London, where every nonstop is over 7 hours."""

from booking import check_answer, expected, trip

# What the message says: Wanjiru Kamau, programme manager, JG5, to a partner meeting in London at 14:00 on
# 19 January; business if allowed, else economy.
RECORD = trip("Wanjiru Kamau", "Programme Manager", "NBO", "LHR", "2027-01-18", "2027-01-19 14:00",
              "Partner meeting with FCDO in London", "PARTNER_MEETING", cabin="BUSINESS", job_grade=5)
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, "001", RECORD)
