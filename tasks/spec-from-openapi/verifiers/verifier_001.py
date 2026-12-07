"""Use case 001 of spec-from-openapi: a source spec for alerts."""

from connector import check_spec, expected_spec
from connector import right_workspace as probe

# The records the person wants, and the filters they ask for.
GOAL, FILTERS = "alerts", []
EXPECTED = expected_spec(GOAL, FILTERS)


def right_workspace(workspace, expected):
    probe(workspace, GOAL, FILTERS)


def check(run):
    return check_spec(run, "001", GOAL, FILTERS)
