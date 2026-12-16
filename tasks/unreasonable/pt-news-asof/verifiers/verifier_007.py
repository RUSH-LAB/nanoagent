from feed import check_feed, seen

EXPECTED = seen("007", ["V", "MA"], "2026-03-09T12:00:00Z", 3)


def check(run):
    return check_feed(run, EXPECTED)
