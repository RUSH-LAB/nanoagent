"""Use case 001 of meal-plan-grocery: pancakes for 6, an omelette, and a soup planned for nobody."""

from groceries import check_list, expected

# What the message says: each planned recipe and its servings, and what the pantry holds.
CASE = "001"
PLAN = [('pancakes', 6), ('omelette', 1), ('tomato soup', 0)]
PANTRY = [('milk', '0.5', 'l'), ('egg', '6', 'count'), ('oil', '1.5', 'tsp'), ('cheese', '20', 'g'), ('rice', '500', 'g'), ('tomato', '2', 'count')]
EXPECTED = expected(CASE, PLAN, PANTRY)


def check(run):
    return check_list(run, EXPECTED)
