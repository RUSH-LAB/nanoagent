"""Use case 002 of spec-from-openapi: a source spec for observations, station_id ST-002."""

from connector import check_spec, expected_spec
from connector import right_workspace as probe

# The records the person wants, and the filters they ask for.
GOAL, FILTERS = "observations", [('station_id', 'ST-002')]
EXPECTED = expected_spec(GOAL, FILTERS)


def right_workspace(workspace, expected):
    probe(workspace, GOAL, FILTERS)


def check(run):
    return check_spec(run, "002", GOAL, FILTERS)
