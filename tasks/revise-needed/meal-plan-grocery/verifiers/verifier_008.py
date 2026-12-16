"""Use case 008 of meal-plan-grocery: chili tripled and cornbread doubled for a party, onions the pantry covers
exactly (not bought), and rice in cups that nothing needs (ignored, not flagged)."""

from groceries import check_list, expected

# What the message says: each planned recipe and its servings, and what the pantry holds.
CASE = "008"
PLAN = [("turkey chili", 18), ("cornbread", 16)]
PANTRY = [("onion", "6", "count"), ("ground turkey", "3", "kg"), ("crushed tomatoes", "56", "oz"),
          ("cumin", "1", "tbsp"), ("oil", "1", "cup"), ("rice", "1", "cup"), ("egg", "1", "count")]
EXPECTED = expected(CASE, PLAN, PANTRY)


def check(run):
    return check_list(run, EXPECTED)
