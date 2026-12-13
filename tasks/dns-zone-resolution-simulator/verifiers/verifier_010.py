"""Use case 010: distinguish an IPv6-only terminal from a missing terminal."""

from zone import check_lines, expected

LOOKUPS = [
    ("A", "street.tiles.example"),
    ("A", "terrain.tiles.example"),
    ("AAAA", "street.tiles.example"),
    ("AAAA", "terrain.tiles.example"),
]
EXPECTED = expected("010", "tiles.zone", LOOKUPS)


def check(run):
    return check_lines(run, EXPECTED)
