"""Use case 006 of metro-route-planner: Berryessa to Pleasant Hill, no closures: the most common ride time on each hop, not the average."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'Berryessa / North San Jose', 'Pleasant Hill / Contra Costa Centre', []
EXPECTED = expected("006", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "006", START, GOAL, CLOSED, EXPECTED)
