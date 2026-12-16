"""Use case 009 of meal-plan-grocery: dal twice in one week, chai every morning for two, and basmati kept by the
cup while the book weighs it (flagged)."""

from groceries import check_list, expected

# What the message says: each planned recipe and its servings, and what the pantry holds.
CASE = "009"
PLAN = [("dal tadka", 4), ("dal tadka", 2), ("jeera rice", 6), ("palak paneer", 3), ("roti", 6),
        ("cucumber raita", 4), ("masala chai", 14)]
PANTRY = [("basmati rice", "3", "cup"), ("toor dal", "1", "kg"), ("milk", "0.5", "l"), ("ghee", "400", "ml"),
          ("onion", "4", "count")]
EXPECTED = expected(CASE, PLAN, PANTRY)


def check(run):
    return check_list(run, EXPECTED)
