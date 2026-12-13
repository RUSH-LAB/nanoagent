"""Use case 007: identical short names resolve within different depot origins."""

from zone import check_lines, expected

LOOKUPS = [
    ("A", "queue.east.freight.example"),
    ("A", "queue.west.freight.example"),
    ("AAAA", "overflow.east.freight.example"),
    ("A", "dispatch.freight.example"),
]
EXPECTED = expected("007", "freight.zone", LOOKUPS)


def check(run):
    return check_lines(run, EXPECTED)
