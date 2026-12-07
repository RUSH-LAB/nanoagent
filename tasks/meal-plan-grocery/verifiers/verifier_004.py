"""Use case 004 of meal-plan-grocery: an omelette and pancakes the pantry already covers."""

from groceries import check_list, expected

# What the message says: each planned recipe and its servings, and what the pantry holds.
CASE = "004"
PLAN = [('omelette', 2), ('pancakes', 2)]
PANTRY = [('egg', '12', 'count'), ('milk', '1', 'l'), ('oil', '250', 'ml'), ('cheese', '0.5', 'lb'), ('flour', '1', 'kg')]
EXPECTED = expected(CASE, PLAN, PANTRY)


def check(run):
    return check_list(run, EXPECTED)
