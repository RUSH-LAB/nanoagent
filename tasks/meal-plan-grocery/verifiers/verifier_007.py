"""Use case 007 of meal-plan-grocery: two recipe books in one week, butter by weight in one and by volume in the
other (flagged), and sugar, flour and milk added up across both."""

from groceries import check_list, expected

# What the message says: each planned recipe and its servings, and what the pantry holds.
CASE = "007"
PLAN = [("minestrone", 6), ("banana bread", 10), ("apple pie", 8), ("sweet potato casserole", 12),
        ("dinner rolls", 24)]
PANTRY = [("flour", "6", "cup"), ("sugar", "2", "cup"), ("egg", "6", "count"), ("milk", "1", "l"),
          ("butter", "1", "lb"), ("cinnamon", "1", "tbsp"), ("apple", "3", "count")]
BOOKS = ("Hart family recipes.txt", "Grandma June's recipes.txt")
EXPECTED = expected(CASE, PLAN, PANTRY, BOOKS)


def check(run):
    return check_list(run, EXPECTED)
