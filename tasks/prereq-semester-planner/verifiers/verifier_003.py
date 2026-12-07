"""Use case 003 of prereq-semester-planner: an export where two courses each require the other."""

from planner import check_semesters, expected

# What the message says: the most credits a term.
CAP = 16
EXPECTED = expected("003", CAP)


def check(run):
    return check_semesters(run, EXPECTED)
