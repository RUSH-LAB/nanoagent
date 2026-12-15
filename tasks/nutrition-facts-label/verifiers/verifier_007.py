"""Use case 007 of nutrition-facts-label: Market granola, per serving: every amount a weight (kg, g, oz), told in the message, with a pantry sheet holding more than the recipe uses."""

from panel import answer, check_answer, parse, sheet

# The servings and the recipe's lines, as the prompt gives them.
SERVINGS = 40
LINES = [parse(line) for line in ['1 kg rolled oats', '400 g almonds', '250 g pumpkin seeds', '12 oz dried cranberries', '300 g maple syrup', '150 g coconut oil', '8 g salt']]
EXPECTED = answer(sheet("007"), SERVINGS, LINES)


def check(run):
    return check_answer(run, EXPECTED)
