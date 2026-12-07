"""Use case 005 of meal-plan-grocery: omelettes for 3 and custard for 4: eggs by count and by weight."""

from groceries import check_list, expected

# What the message says: each planned recipe and its servings, and what the pantry holds.
CASE = "005"
PLAN = [('omelette', 3), ('custard', 4)]
PANTRY = [('cheese', '50', 'g'), ('milk', '2', 'cup'), ('sugar', '100', 'g'), ('egg', '6', 'count')]
EXPECTED = expected(CASE, PLAN, PANTRY)


def check(run):
    return check_list(run, EXPECTED)
