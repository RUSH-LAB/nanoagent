"""Use case 002 of prereq-semester-planner: a data science certificate at 10 credits a term."""

from planner import check_semesters, expected

# What the message says: the most credits a term.
CAP = 10
EXPECTED = expected("002", CAP)


def check(run):
    return check_semesters(run, EXPECTED)
