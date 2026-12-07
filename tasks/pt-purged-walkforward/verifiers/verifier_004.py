"""Use case 004 of pt-purged-walkforward: a year with 20-day labels and a 5-day embargo: exactly one fold."""

from folds import check_folds, expected

# What the message says: the train, validation and test lengths, the label horizon and the embargo.
TRAIN, VALIDATION, TEST, HORIZON, EMBARGO = 100, 50, 50, 20, 5
EXPECTED = expected("004", "prices.csv", TRAIN, VALIDATION, TEST, HORIZON, EMBARGO)


def check(run):
    return check_folds(run, EXPECTED)
