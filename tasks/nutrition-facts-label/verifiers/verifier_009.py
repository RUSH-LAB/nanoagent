"""Use case 009 of nutrition-facts-label: Frosted chocolate cupcakes, per serving: a recipe in two parts, with butter and vanilla in both."""

from panel import answer, check_answer, recipe_file, sheet

EXPECTED = answer(sheet("009"), *recipe_file("009", "cupcakes.txt"))


def check(run):
    return check_answer(run, EXPECTED)
