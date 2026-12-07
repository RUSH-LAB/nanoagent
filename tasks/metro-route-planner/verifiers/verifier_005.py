"""Use case 005 of metro-route-planner: Union City to Milpitas: the bus bridge's one ride loses to two trains."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'Union City', 'Milpitas', []
EXPECTED = expected("005", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "005", START, GOAL, CLOSED, EXPECTED)
