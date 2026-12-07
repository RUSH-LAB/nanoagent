"""Use case 003 of meal-plan-grocery: lentil stew for 4 and tomato soup for 2, sharing onion and stock."""

from groceries import check_list, expected

# What the message plans: each recipe and its servings.
PLAN = [('lentil stew', 4), ('tomato soup', 2)]
EXPECTED = expected("003", PLAN)


def check(run):
    return check_list(run, EXPECTED)
