"""Use case 002 of metro-route-planner: Galleria to Downtown, where the route with fewer rides is slower."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'Galleria', 'Downtown', []
EXPECTED = expected("002", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "002", START, GOAL, CLOSED, EXPECTED)
