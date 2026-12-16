"""Use case 010 of meal-plan-grocery: an almost empty pantry, every recipe scaled by one and a half, so counts like
4.5 onions round up."""

from groceries import check_list, expected

# What the message says: each planned recipe and its servings, and what the pantry holds.
CASE = "010"
PLAN = [("chana masala", 6), ("aloo gobi", 6), ("roti", 6), ("cucumber raita", 6), ("masala chai", 2)]
PANTRY = [("oil", "500", "ml"), ("salt", "1", "kg")]
EXPECTED = expected(CASE, PLAN, PANTRY)


def check(run):
    return check_list(run, EXPECTED)
