"""Use case 001 of metro-route-planner: Downtown to Medical Center with Museum District closed."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'Downtown', 'Medical Center', ['Museum District']
EXPECTED = expected("001", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "001", START, GOAL, CLOSED, EXPECTED)
