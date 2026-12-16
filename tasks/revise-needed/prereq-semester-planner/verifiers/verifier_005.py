"""Use case 005 of prereq-semester-planner: a full-time economics major at 16 credits."""

from planner import check_semesters, expected

# What the message says: the most credits a term.
CAP = 16
EXPECTED = expected("005", CAP)


def check(run):
    return check_semesters(run, EXPECTED)
