"""Use case 002 of pt-purged-walkforward: half a year with next-day labels and no embargo, the last fold ending on the last session."""

from folds import check_folds, expected

# What the message says: the train, validation and test lengths, the label horizon and the embargo.
TRAIN, VALIDATION, TEST, HORIZON, EMBARGO = 60, 20, 10, 1, 0
EXPECTED = expected("002", "daily_bars.csv", TRAIN, VALIDATION, TEST, HORIZON, EMBARGO)


def check(run):
    return check_folds(run, EXPECTED)
