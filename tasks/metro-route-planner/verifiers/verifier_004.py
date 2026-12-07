"""Use case 004 of metro-route-planner: Heights to Medical Center with Midtown closed."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'Heights', 'Medical Center', ['Midtown']
EXPECTED = expected("004", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "004", START, GOAL, CLOSED, EXPECTED)
