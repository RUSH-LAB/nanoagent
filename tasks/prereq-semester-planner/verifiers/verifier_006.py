"""Use case 006 of prereq-semester-planner: a pre-med student at 12 credits."""

from planner import check_semesters, expected

# What the message says: the most credits a term.
CAP = 12
EXPECTED = expected("006", CAP)


def check(run):
    return check_semesters(run, EXPECTED)
