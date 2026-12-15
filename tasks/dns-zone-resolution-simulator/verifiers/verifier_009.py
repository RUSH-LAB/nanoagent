"""Use case 009: owner inheritance and an address set split across record blocks."""

from zone import check_lines, expected

LOOKUPS = [
    ("A", "captions.festival.example"),
    ("AAAA", "captions.festival.example"),
    ("A", "rehearsal.festival.example"),
    ("AAAA", "rehearsal.festival.example"),
]
EXPECTED = expected("009", "festival.zone", LOOKUPS)


def check(run):
    return check_lines(run, EXPECTED)
