"""Use case 008 of prereq-semester-planner: an architecture student at 15 credits whose export names a course not on it."""

from planner import check_semesters, expected

# What the message says: the most credits a term.
CAP = 15
EXPECTED = expected("008", CAP)


def check(run):
    return check_semesters(run, EXPECTED)
