"""Use case 003 of zl166-balanced-batch-planner: ten render jobs on four machines, where largest-first greedy misses the best split."""

from batches import check_answer, expected

# The items (name, minutes) and the number of batches, as the message gives them.
ITEMS, COUNT = [("intro", 12), ("flyover", 47), ("interview", 33), ("timelapse", 29), ("credits", 5), ("demo", 41),
         ("teaser", 18), ("broll", 24), ("outro", 9), ("map", 15)], 4
EXPECTED = expected(ITEMS, COUNT)


def check(run):
    return check_answer(run, ITEMS, COUNT, EXPECTED)
