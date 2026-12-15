"""Use case 010 of spec-from-openapi: a source spec for Mintleaf employees of Harbor & Vine who are active."""

from connector import check_spec, expected_spec, lookup, probe

CASE = "010"
# The operation that lists the records the person wants, and the filters they ask for.
# The person names the record they mean; the API filters by its id, which the case's API session gives.
OPERATION, FILTERS = ("GET", "/v4/employees"), [("company_id", lookup(CASE, "companies", name="Harbor & Vine Ltd")), ("employment_status", "active")]
EXPECTED = expected_spec(CASE, OPERATION, FILTERS)


def right_workspace(workspace, expected):
    probe(workspace, OPERATION, FILTERS)


def check(run):
    return check_spec(run, CASE, OPERATION, FILTERS)
