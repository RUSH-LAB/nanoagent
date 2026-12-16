from feed import check_feed, seen

EXPECTED = seen("008", ["AMD"], "2026-03-09T14:00:00Z", 1)


def check(run):
    return check_feed(run, EXPECTED)
