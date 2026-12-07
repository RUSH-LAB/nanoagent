"""Use case 005 of metro-route-planner: Montrose to EaDo with Downtown closed: a long way round."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'Montrose', 'EaDo', ['Downtown']
EXPECTED = expected("005", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "005", START, GOAL, CLOSED, EXPECTED)
