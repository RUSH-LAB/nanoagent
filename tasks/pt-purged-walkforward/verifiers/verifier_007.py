from folds import check_folds, expected

EXPECTED = expected("007", "daily_bars.csv", 60, 15, 10, 5, 3)


def check(run):
    return check_folds(run, EXPECTED)
