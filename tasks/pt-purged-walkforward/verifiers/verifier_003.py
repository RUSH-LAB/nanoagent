"""Use case 003 of pt-purged-walkforward: one quarter of data, too short for one fold."""

from folds import check_folds, expected

# What the message says: the train, validation and test lengths, the label horizon and the embargo.
TRAIN, VALIDATION, TEST, HORIZON, EMBARGO = 40, 10, 10, 5, 1
EXPECTED = expected("003", "q1_2025.csv", TRAIN, VALIDATION, TEST, HORIZON, EMBARGO)


def check(run):
    return check_folds(run, EXPECTED)
