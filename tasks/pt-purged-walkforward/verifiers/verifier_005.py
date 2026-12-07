"""Use case 005 of pt-purged-walkforward: a year of futures bars: 150/25/10 with 10-day labels and a 5-day embargo."""

from folds import check_folds, expected

# What the message says: the train, validation and test lengths, the label horizon and the embargo.
TRAIN, VALIDATION, TEST, HORIZON, EMBARGO = 150, 25, 10, 10, 5
EXPECTED = expected("005", "es_daily.csv", TRAIN, VALIDATION, TEST, HORIZON, EMBARGO)


def check(run):
    return check_folds(run, EXPECTED)
