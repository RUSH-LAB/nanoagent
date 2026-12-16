"""Use case 005 of sz-event-session-groups: a 20-minute rule over a longer stretch."""

from sessions import check_sessions, expected

# What the message says: the inactivity gap, in minutes, that ends a session.
GAP = 20
EXPECTED = expected("005", GAP)


def check(run):
    return check_sessions(run, EXPECTED)
