"""Use case 004 of grocery-basket-optimizer: the cheapest order from office-order.txt."""

from grocery import check_order, expected

# What the prompt asks for: (search, amount, unit (count, g or ml), labels every product must have).
NEEDS = [('coffee beans', 3000, 'g', ['Fairtrade']), ('semi-skimmed milk', 6000, 'ml', [])]
EXPECTED = expected("004", 'office-order.txt', NEEDS)


def check(run):
    return check_order(run, "004", 'office-order.txt', NEEDS, EXPECTED)
