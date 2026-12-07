"""Use case 002 of meal-plan-grocery: custard, pancakes and lentil stew, with butter kept by the stick."""

from groceries import check_list, expected

# What the message plans: each recipe and its servings.
PLAN = [('custard', 2), ('pancakes', 2), ('lentil stew', 1)]
EXPECTED = expected("002", PLAN)


def check(run):
    return check_list(run, EXPECTED)
