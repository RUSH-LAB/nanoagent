"""Use case 005 of grocery-basket-optimizer: the cheapest order from results.txt."""

from grocery import check_order, expected

# What the prompt asks for: (search, amount, unit (count, g or ml), labels every product must have).
NEEDS = [('eggs', 18, 'count', ['Organic', 'Free range']), ('oats', 1000, 'g', ['Gluten free'])]
EXPECTED = expected("005", 'results.txt', NEEDS)


def check(run):
    return check_order(run, "005", 'results.txt', NEEDS, EXPECTED)
