"""Use case 007 of metro-route-planner: Hayward to Milpitas with Fremont closed: only the Union City to Warm Springs bus bridge gets around it."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'Hayward', 'Milpitas', ['Fremont']
EXPECTED = expected("007", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "007", START, GOAL, CLOSED, EXPECTED)
