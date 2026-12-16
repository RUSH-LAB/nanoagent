"""Use case 002 of fsd-africa-flight-policy: a non-executive director to a board meeting in Johannesburg, asking for business."""

from booking import check_answer, expected, trip

# What the message says: Dr Thandiwe Mokoena, non-executive director (a Board member, no job grade), to the
# board meeting in Johannesburg at 09:00 on 27 January; asks for business.
RECORD = trip("Thandiwe Mokoena", "Non-executive Director", "NBO", "JNB", "2027-01-26", "2027-01-27 09:00",
              "Board meeting in Johannesburg", "BOARD_MEETING", cabin="BUSINESS", role="NON_EXECUTIVE_DIRECTOR",
              exco_or_board_member=True)
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
