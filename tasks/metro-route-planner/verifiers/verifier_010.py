"""Use case 010 of metro-route-planner: Dublin/Pleasanton to SFO with Glen Park and Balboa Park closed: only the 24th Street to Daly City bus bridge gets around them."""

from trips import check_route, expected

# What the message says: where the trip starts and ends, and which stations are closed.
START, GOAL, CLOSED = 'Dublin / Pleasanton', 'San Francisco International Airport', ['Glen Park', 'Balboa Park']
EXPECTED = expected("010", START, GOAL, CLOSED)


def check(run):
    return check_route(run, "010", START, GOAL, CLOSED, EXPECTED)
