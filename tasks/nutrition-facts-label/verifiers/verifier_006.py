"""Use case 006 of nutrition-facts-label: Honey lemon iced tea, per serving: a drink whose calories fall in the 5 to 50 band."""

from panel import answer, check_answer, recipe_file, sheet

EXPECTED = answer(sheet("006"), *recipe_file("006", "iced_tea.txt"))


def check(run):
    return check_answer(run, EXPECTED)
