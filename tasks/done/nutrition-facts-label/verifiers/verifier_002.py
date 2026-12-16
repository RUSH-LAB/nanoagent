"""Use case 002 of nutrition-facts-label: Banana oat cookies, per serving."""

from panel import answer, check_answer, parse, sheet

# The servings and the recipe's lines, as the prompt gives them.
SERVINGS = 10
LINES = [parse(line) for line in ['2 bananas', '1 1/2 cups rolled oats', '1/4 cup peanut butter', '2 tbsp honey', '1/2 cup chocolate chips']]
EXPECTED = answer(sheet("002"), SERVINGS, LINES)


def check(run):
    return check_answer(run, EXPECTED)
