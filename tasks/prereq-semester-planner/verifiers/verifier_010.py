"""Use case 010 of prereq-semester-planner: a part-time business student at 7 credits."""

from planner import check_semesters, expected

# What the message says: the most credits a term.
CAP = 7
EXPECTED = expected("010", CAP)


def check(run):
    return check_semesters(run, EXPECTED)
