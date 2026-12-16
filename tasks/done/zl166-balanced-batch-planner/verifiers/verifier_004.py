"""Use case 004 of zl166-balanced-batch-planner: seven exam questions among four graders, where the best split is above the average."""

from batches import check_answer, expected

# The items (name, minutes) and the number of batches, as the message gives them.
ITEMS, COUNT = [("Q1", 35), ("Q2", 20), ("Q3", 50), ("Q4", 25), ("Q5", 40), ("Q6", 15), ("Q7", 30)], 4
EXPECTED = expected(ITEMS, COUNT)


def check(run):
    return check_answer(run, ITEMS, COUNT, EXPECTED)
