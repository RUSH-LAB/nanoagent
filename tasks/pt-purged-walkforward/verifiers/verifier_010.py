from folds import check_folds, expected

EXPECTED = expected("010", "es_daily.csv", 30, 45, 15, 5, 1)


def check(run):
    return check_folds(run, EXPECTED)
