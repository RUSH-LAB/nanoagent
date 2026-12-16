"""Use case 008 of metro-route-planner: Antioch to Concord, no closures: the most common ride time on each hop, not the average."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'Antioch', 'Concord', []
EXPECTED = expected("008", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "008", START, GOAL, CLOSED, EXPECTED)
