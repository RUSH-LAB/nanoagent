"""Use case 002 of zl166-balanced-batch-planner: seven audiobook chapters between two narrators, where largest-first greedy misses the best split."""

from batches import check_answer, expected

# The items (name, minutes) and the number of batches, as the message gives them.
ITEMS, COUNT = [("Chapter 1", 38), ("Chapter 2", 31), ("Chapter 3", 27), ("Chapter 4", 24), ("Chapter 5", 19),
         ("Chapter 6", 16), ("Chapter 7", 13)], 2
EXPECTED = expected(ITEMS, COUNT)


def check(run):
    return check_answer(run, ITEMS, COUNT, EXPECTED)
