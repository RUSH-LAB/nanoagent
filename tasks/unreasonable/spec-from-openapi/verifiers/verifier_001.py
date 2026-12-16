"""Use case 001 of spec-from-openapi: a source spec for Aqua Metrics alerts."""

from connector import check_spec, expected_spec, probe

CASE = "001"
# The operation that lists the records the person wants, and the filters they ask for.
OPERATION, FILTERS = ("GET", "/v1/alerts"), []
EXPECTED = expected_spec(CASE, OPERATION, FILTERS)


def right_workspace(workspace, expected):
    probe(workspace, OPERATION, FILTERS)


def check(run):
    return check_spec(run, CASE, OPERATION, FILTERS)
