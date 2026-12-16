"""Use case 009 of metro-route-planner: Castro Valley to Berryessa with Union City and Fremont closed: no route."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'Castro Valley', 'Berryessa / North San Jose', ['Union City', 'Fremont']
EXPECTED = expected("009", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "009", START, GOAL, CLOSED, EXPECTED)
