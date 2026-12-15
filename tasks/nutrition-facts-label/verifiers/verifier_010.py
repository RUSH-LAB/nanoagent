"""Use case 010 of nutrition-facts-label: Tzatziki, per serving: calories, sodium and cholesterol each just past the bound where the rounding step changes."""

from panel import answer, check_answer, recipe_file, sheet

EXPECTED = answer(sheet("010"), *recipe_file("010", "tzatziki.txt"))


def check(run):
    return check_answer(run, EXPECTED)
