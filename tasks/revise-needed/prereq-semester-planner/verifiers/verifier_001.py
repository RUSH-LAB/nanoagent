"""Use case 001 of prereq-semester-planner: a part-time CS minor at 8 credits a term."""

from planner import check_semesters, expected

# What the message says: the most credits a term.
CAP = 8
EXPECTED = expected("001", CAP)


def check(run):
    return check_semesters(run, EXPECTED)
