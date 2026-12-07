"""Use case 005 of hillrom-flight-policy: the CFO would be the third named officer on the flight of the CEO and the Chief Legal Officer."""

from booking import check_answer, expected, trip

# What the message says: Alan Brooks, Chief Financial Officer (on the ELT), Chicago to LaGuardia on 9 December for
# the board meeting; economy; the CEO and the Chief Legal Officer are booked on UA 375.
RECORD = trip("Alan Brooks", "Chief Financial Officer", "ORD", "LGA", "2026-12-09", "Quarterly board meeting",
              "BOARD_MEETING", "ECONOMY", elt_member=True,
              colleagues=[("Marcus Hale", "President and CEO", True, ["UA 375"]),
                          ("Joan Whitaker", "SVP Corporate Secretary & Chief Legal Officer", True, ["UA 375"])])
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
