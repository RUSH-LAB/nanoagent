"""Use case 001 of grocery-basket-optimizer: the cheapest order from search-results.txt."""

from grocery import check_order, expected

# What the prompt asks for: (search, amount, unit (count, g or ml), labels every product must have).
NEEDS = [('eggs', 10, 'count', ['Free range']), ('milk', 1500, 'ml', ['Lactose free']), ('flour', 2000, 'g', [])]
EXPECTED = expected("001", 'search-results.txt', NEEDS)


def check(run):
    return check_order(run, "001", 'search-results.txt', NEEDS, EXPECTED)
