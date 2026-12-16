"""Use case 009 of prereq-semester-planner: an ECE student at 14 credits whose export has a prerequisite loop with courses behind it."""

from planner import check_semesters, expected

# What the message says: the most credits a term.
CAP = 14
EXPECTED = expected("009", CAP)


def check(run):
    return check_semesters(run, EXPECTED)
