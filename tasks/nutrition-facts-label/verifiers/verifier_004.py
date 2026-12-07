"""Use case 004 of nutrition-facts-label: Lemon garlic dressing, per serving."""

from panel import answer, check_answer, recipe_file, sheet

EXPECTED = answer(sheet("004"), *recipe_file("004", "dressing.txt"))


def check(run):
    return check_answer(run, EXPECTED)
