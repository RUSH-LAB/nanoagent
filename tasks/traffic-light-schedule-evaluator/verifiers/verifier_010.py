"""Use case 010: several groups can share the next green across the hour."""

from crossings import answer, check_answer

SIGNALS = [("Museum", "12:59:37", 12, 4, 17)]
ARRIVALS = [
    ("Blue", "Museum", "12:59:48"),
    ("Gold", "Museum", "12:59:50"),
    ("Teal", "Museum", "13:00:00"),
    ("Rose", "Museum", "13:00:00"),
    ("Lime", "Museum", "13:00:10"),
]
EXPECTED = answer(SIGNALS, ARRIVALS)


def check(run):
    return check_answer(run, EXPECTED)
