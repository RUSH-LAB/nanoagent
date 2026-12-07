"""Use case 002 of meal-plan-grocery: custard, pancakes and lentil stew, with butter kept by the stick."""

from groceries import check_list, expected

# What the message says: each planned recipe and its servings, and what the pantry holds (a stick of butter counts as 1).
CASE = "002"
PLAN = [('custard', 2), ('pancakes', 2), ('lentil stew', 1)]
PANTRY = [('milk', '1', 'cup'), ('butter', '1', 'count'), ('lentil', '0.25', 'kg'), ('carrot', '5', 'count')]
EXPECTED = expected(CASE, PLAN, PANTRY)


def check(run):
    return check_list(run, EXPECTED)
