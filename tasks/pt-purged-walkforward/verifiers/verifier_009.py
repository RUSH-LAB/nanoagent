from folds import check_folds, expected

EXPECTED = expected("009", "prices.csv", 90, 10, 21, 15, 2)


def check(run):
    return check_folds(run, EXPECTED)
