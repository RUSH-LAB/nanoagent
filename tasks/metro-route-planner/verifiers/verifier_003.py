"""Use case 003 of metro-route-planner: Northline to Webster, which no ride connects."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'Northline', 'Webster', []
EXPECTED = expected("003", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "003", START, GOAL, CLOSED, EXPECTED)
