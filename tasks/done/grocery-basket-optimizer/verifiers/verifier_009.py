"""Use case 009 of grocery-basket-optimizer: the cheapest order from pantry.txt."""

from grocery import check_order, expected

# What the prompt asks for: (search, amount, unit (count, g or ml), labels every product must have).
NEEDS = [('jasmine rice', 5000, 'g', []), ('extra virgin olive oil', 1500, 'ml', []), ('chickpeas', 10, 'count', []), ('brown sugar', 2000, 'g', [])]
EXPECTED = expected("009", 'pantry.txt', NEEDS)


def check(run):
    return check_order(run, "009", 'pantry.txt', NEEDS, EXPECTED)
