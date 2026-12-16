from feed import check_feed, seen

EXPECTED = seen("009", ["COST", "TGT"], "2026-03-09T16:00:00Z", 4)


def check(run):
    return check_feed(run, EXPECTED)
