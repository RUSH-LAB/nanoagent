"""Use case 003 of nutrition-facts-label: Weeknight chili, per serving."""

from panel import answer, check_answer, recipe_file, sheet

EXPECTED = answer(sheet("003"), *recipe_file("003", "chili.txt"))


def check(run):
    return check_answer(run, EXPECTED)
