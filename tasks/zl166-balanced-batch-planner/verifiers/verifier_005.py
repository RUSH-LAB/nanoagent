"""Use case 005 of zl166-balanced-batch-planner: three sessions for four rooms, each room to get at least one: no split."""

from batches import check_answer, expected

# The items (name, minutes) and the number of batches, as the message gives them.
ITEMS, COUNT = [("keynote", 60), ("panel", 45), ("workshop", 90)], 4
EXPECTED = expected(ITEMS, COUNT)


def check(run):
    return check_answer(run, ITEMS, COUNT, EXPECTED)
