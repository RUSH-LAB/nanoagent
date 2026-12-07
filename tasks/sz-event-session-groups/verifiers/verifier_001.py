"""Use case 001 of sz-event-session-groups: a 30-minute inactivity rule over one morning."""

from sessions import check_sessions, expected

# What the message says: the inactivity gap, in minutes, that ends a session.
GAP = 30
EXPECTED = expected("001", GAP)


def check(run):
    return check_sessions(run, EXPECTED)
