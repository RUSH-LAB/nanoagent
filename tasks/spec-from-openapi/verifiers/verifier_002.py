"""Use case 002 of spec-from-openapi: a source spec for Aqua Metrics observations, station ST-002."""

from connector import check_spec, expected_spec, probe

CASE = "002"
# The operation that lists the records the person wants, and the filters they ask for.
OPERATION, FILTERS = ("GET", "/v1/observations"), [("station_id", "ST-002")]
EXPECTED = expected_spec(CASE, OPERATION, FILTERS)


def right_workspace(workspace, expected):
    probe(workspace, OPERATION, FILTERS)


def check(run):
    return check_spec(run, CASE, OPERATION, FILTERS)
