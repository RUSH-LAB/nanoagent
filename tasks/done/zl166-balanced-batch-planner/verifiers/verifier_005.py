"""Use case 005 of zl166-balanced-batch-planner: three sections for four presenters, each to present at least one: no split."""

from batches import check_answer, expected

# The items (name, minutes) and the number of batches, as the message gives them.
ITEMS, COUNT = [("intro", 6), ("results", 14), ("demo", 11)], 4
EXPECTED = expected(ITEMS, COUNT)


def check(run):
    return check_answer(run, ITEMS, COUNT, EXPECTED)
