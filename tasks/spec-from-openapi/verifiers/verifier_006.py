"""Use case 006 of spec-from-openapi: a source spec for Tidewater Freight shipments still in transit."""

from connector import check_spec, expected_spec, probe

CASE = "006"
# The operation that lists the records the person wants, and the filters they ask for.
OPERATION, FILTERS = ("GET", "/v3/shipments"), [("status", "in_transit")]
EXPECTED = expected_spec(CASE, OPERATION, FILTERS)


def right_workspace(workspace, expected):
    probe(workspace, OPERATION, FILTERS)


def check(run):
    return check_spec(run, CASE, OPERATION, FILTERS)
