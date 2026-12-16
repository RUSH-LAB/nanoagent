"""Use case 003 of meal-plan-grocery: lentil stew for 4 and tomato soup for 2, sharing onion and stock."""

from groceries import check_list, expected

# What the message says: each planned recipe and its servings, and what the pantry holds.
CASE = "003"
PLAN = [('lentil stew', 4), ('tomato soup', 2)]
PANTRY = [('onion', '3', 'count'), ('stock', '1', 'l'), ('lentil', '200', 'g'), ('oil', '2', 'tbsp')]
EXPECTED = expected(CASE, PLAN, PANTRY)


def check(run):
    return check_list(run, EXPECTED)
