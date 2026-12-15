from folds import check_folds, expected

EXPECTED = expected("008", "q1_2025.csv", 24, 8, 3, 1, 4)


def check(run):
    return check_folds(run, EXPECTED)
