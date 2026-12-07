"""Use case 003 of metro-route-planner: 16th Street Mission to Balboa Park with Glen Park closed: the bus bridge around it."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = '16th Street / Mission', 'Balboa Park', ['Glen Park']
EXPECTED = expected("003", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "003", START, GOAL, CLOSED, EXPECTED)
