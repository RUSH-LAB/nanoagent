"""Use case 005 of meal-plan-grocery: omelettes for 3 and custard for 4: eggs by count and by weight."""

from groceries import check_list, expected

# What the message plans: each recipe and its servings.
PLAN = [('omelette', 3), ('custard', 4)]
EXPECTED = expected("005", PLAN)


def check(run):
    return check_list(run, EXPECTED)
