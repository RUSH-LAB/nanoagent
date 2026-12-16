"""Use case 004 of metro-route-planner: Antioch to San Francisco International Airport, across the whole system."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'Antioch', 'San Francisco International Airport', []
EXPECTED = expected("004", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "004", START, GOAL, CLOSED, EXPECTED)
