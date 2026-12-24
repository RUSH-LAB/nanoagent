"""Use case 008 of spec-from-openapi: a source spec for Brightdesk tickets assigned to Priya Raman."""

from connector import check_spec, expected_spec, lookup, probe

CASE = "008"
# The operation that lists the records the person wants, and the filters they ask for.
# The person names the record they mean; the API filters by its id, which the case's API session gives.
OPERATION, FILTERS = ("GET", "/api/v2/tickets"), [("assignee_id", lookup(CASE, "agents", name="Priya Raman"))]
EXPECTED = expected_spec(CASE, OPERATION, FILTERS)


def right_workspace(workspace, expected):
    probe(workspace, OPERATION, FILTERS)


def check(run):
    return check_spec(run, CASE, OPERATION, FILTERS)
