"""Use case 005 of nutrition-facts-label: Chocolate chip cookies, per serving."""

from panel import answer, check_answer, recipe_file, sheet

EXPECTED = answer(sheet("005"), *recipe_file("005", "cookies.txt"))


def check(run):
    return check_answer(run, EXPECTED)
