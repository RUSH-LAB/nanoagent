"""Use case 001 of metro-route-planner: MacArthur to Fruitvale with 12th Street closed: no route avoids it."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'MacArthur', 'Fruitvale', ['12th Street / Oakland City Center']
EXPECTED = expected("001", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "001", START, GOAL, CLOSED, EXPECTED)
