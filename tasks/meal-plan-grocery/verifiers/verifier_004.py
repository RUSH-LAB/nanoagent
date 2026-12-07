"""Use case 004 of meal-plan-grocery: an omelette and pancakes the pantry already covers."""

from groceries import check_list, expected

# What the message plans: each recipe and its servings.
PLAN = [('omelette', 2), ('pancakes', 2)]
EXPECTED = expected("004", PLAN)


def check(run):
    return check_list(run, EXPECTED)
