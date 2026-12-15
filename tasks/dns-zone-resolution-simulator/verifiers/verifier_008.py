"""Use case 008: mixed-case requests share an alias target without sharing lookup state."""

from zone import check_lines, expected

LOOKUPS = [
    ("AAAA", "Feed.Radio.Example"),
    ("AAAA", "LIVE.radio.example"),
    ("A", "Feed.Radio.Example"),
]
EXPECTED = expected("008", "radio.zone", LOOKUPS)


def check(run):
    return check_lines(run, EXPECTED)
