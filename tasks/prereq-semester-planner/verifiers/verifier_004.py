"""Use case 004 of prereq-semester-planner: a part-time nursing student at 6 credits with an 8-credit practicum."""

from planner import check_semesters, expected

# What the message says: the most credits a term.
CAP = 6
EXPECTED = expected("004", CAP)


def check(run):
    return check_semesters(run, EXPECTED)
