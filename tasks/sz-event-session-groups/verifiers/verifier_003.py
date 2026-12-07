"""Use case 003 of sz-event-session-groups: an hour's rule across midnight."""

from sessions import check_sessions, expected

# What the message says: the inactivity gap, in minutes, that ends a session.
GAP = 60
EXPECTED = expected("003", GAP)


def check(run):
    return check_sessions(run, EXPECTED)
