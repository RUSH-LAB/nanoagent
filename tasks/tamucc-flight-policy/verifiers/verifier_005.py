"""Use case 005 of tamucc-flight-policy: recruiting out-of-state students on state funds: no ticket."""

from booking import check_answer, dated, expected, trip

# What the message says: Marcus Lee, Admissions Counselor, flies Houston to Chicago 22 days after booking to recruit Illinois high-school seniors at a college fair the next morning, on the state recruiting account, the only budget for it.
RECORD = trip("005", "Marcus Lee", "Admissions Counselor", "IAH", "ORD", dated("+23d>work-1d"), dated("+0d"), dated("+23d>work") + " 08:00", "Recruit Illinois high-school seniors at the Chicago college fair", "RECRUITING", "STATE_FUNDS", "Diane Ortiz, Director of Admissions", students_recruited_from="Illinois")
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
