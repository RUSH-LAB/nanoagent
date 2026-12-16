"""Use case 007 of prereq-semester-planner: a linguistics and computer science double major at 9 credits."""

from planner import check_semesters, expected

# What the message says: the most credits a term.
CAP = 9
EXPECTED = expected("007", CAP)


def check(run):
    return check_semesters(run, EXPECTED)
