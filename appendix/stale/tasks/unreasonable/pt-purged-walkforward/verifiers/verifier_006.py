from folds import check_folds, expected

EXPECTED = expected("006", "prices.csv", 80, 20, 10, 8, 0)


def check(run):
    return check_folds(run, EXPECTED)
