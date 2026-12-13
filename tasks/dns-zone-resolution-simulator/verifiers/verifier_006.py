"""Use case 006: the ticket aliases terminate at the zone apex."""

from zone import check_lines, expected

LOOKUPS = [
    ("A", "tickets.playhouse.example"),
    ("AAAA", "tickets.playhouse.example"),
    ("A", "playhouse.example"),
]
EXPECTED = expected("006", "playhouse.zone", LOOKUPS)


def check(run):
    return check_lines(run, EXPECTED)
