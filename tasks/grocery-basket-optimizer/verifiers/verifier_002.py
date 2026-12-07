"""Use case 002 of grocery-basket-optimizer: the cheapest order from basket.txt."""

from grocery import check_order, expected

# What the prompt asks for: (search, amount, unit (count, g or ml), labels every product must have).
NEEDS = [('penne', 1500, 'g', []), ('chopped tomatoes', 1200, 'g', ['Organic']), ('hard cheese', 200, 'g', ['Vegetarian'])]
EXPECTED = expected("002", 'basket.txt', NEEDS)


def check(run):
    return check_order(run, "002", 'basket.txt', NEEDS, EXPECTED)
