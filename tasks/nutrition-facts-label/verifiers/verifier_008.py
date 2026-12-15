"""Use case 008 of nutrition-facts-label: Fresno hot sauce, per serving: a serving so small that calories and most nutrients declare as 0 or less than 1 g."""

from panel import answer, check_answer, recipe_file, sheet

EXPECTED = answer(sheet("008"), *recipe_file("008", "hot_sauce.txt"))


def check(run):
    return check_answer(run, EXPECTED)
