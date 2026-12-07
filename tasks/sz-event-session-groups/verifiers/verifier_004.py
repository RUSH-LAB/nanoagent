"""Use case 004 of sz-event-session-groups: a 45-minute rule with many ties."""

from sessions import check_sessions, expected

# What the message says: the inactivity gap, in minutes, that ends a session.
GAP = 45
EXPECTED = expected("004", GAP)


def check(run):
    return check_sessions(run, EXPECTED)
