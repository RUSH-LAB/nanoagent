"""Use case 002 of metro-route-planner: Oakland International Airport to Powell Street: the airport's platforms are named otherwise than its station."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'Oakland International Airport', 'Powell Street', []
EXPECTED = expected("002", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "002", START, GOAL, CLOSED, EXPECTED)
