"""Use case 001 of nutrition-facts-label: Silver dollar pancakes, per serving."""

from panel import answer, check_answer, recipe_file, sheet

EXPECTED = answer(sheet("001"), *recipe_file("001", "pancakes.txt"))


def check(run):
    return check_answer(run, EXPECTED)
