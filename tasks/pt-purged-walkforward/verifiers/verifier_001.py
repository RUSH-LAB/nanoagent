"""Use case 001 of pt-purged-walkforward: a year of daily bars: 120/40/20 with 5-day labels and a 2-day embargo."""

from folds import check_folds, expected

# What the message says: the train, validation and test lengths, the label horizon and the embargo.
TRAIN, VALIDATION, TEST, HORIZON, EMBARGO = 120, 40, 20, 5, 2
EXPECTED = expected("001", "prices.csv", TRAIN, VALIDATION, TEST, HORIZON, EMBARGO)


def check(run):
    return check_folds(run, EXPECTED)
