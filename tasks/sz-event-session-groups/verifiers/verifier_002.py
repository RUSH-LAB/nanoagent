"""Use case 002 of sz-event-session-groups: a 15-minute rule."""

from sessions import check_sessions, expected

# What the message says: the inactivity gap, in minutes, that ends a session.
GAP = 15
EXPECTED = expected("002", GAP)


def check(run):
    return check_sessions(run, EXPECTED)
