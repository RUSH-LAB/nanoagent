"""Use case 006 of meal-plan-grocery: oats every weekday for two, butter kept by the stick but needed by the
tablespoon (flagged), and carrots in the pantry that no meal needs (ignored)."""

from groceries import check_list, expected

# What the message says: each planned recipe and its servings, and what the pantry holds.
CASE = "006"
PLAN = [("turkey chili", 6), ("cornbread", 8), ("chicken stir fry", 4), ("overnight oats", 10)]
PANTRY = [("flour", "5", "lb"), ("milk", "4", "cup"), ("onion", "3", "count"), ("egg", "12", "count"),
          ("rice", "2", "lb"), ("butter", "1", "count"), ("carrot", "1", "lb"), ("honey", "1", "cup")]
EXPECTED = expected(CASE, PLAN, PANTRY)


def check(run):
    return check_list(run, EXPECTED)
