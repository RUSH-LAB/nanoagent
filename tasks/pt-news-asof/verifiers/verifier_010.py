from feed import check_feed, seen

EXPECTED = seen("010", ["F"], "2026-03-09T20:00:00Z", 6)


def check(run):
    return check_feed(run, EXPECTED)
