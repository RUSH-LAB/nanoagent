from feed import check_feed, seen

EXPECTED = seen("006", ["DAL"], "2026-03-09T10:00:00Z", 2)


def check(run):
    return check_feed(run, EXPECTED)
