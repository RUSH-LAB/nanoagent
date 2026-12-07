"""Use case 001 of meal-plan-grocery: pancakes for 6, an omelette, and a soup planned for nobody."""

from groceries import check_list, expected

# What the message plans: each recipe and its servings.
PLAN = [('pancakes', 6), ('omelette', 1), ('tomato soup', 0)]
EXPECTED = expected("001", PLAN)


def check(run):
    return check_list(run, EXPECTED)
