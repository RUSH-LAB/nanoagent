"""Use case 007 of grocery-basket-optimizer: the cheapest order from weekly-shop.txt."""

from grocery import check_order, expected

# What the prompt asks for: (search, amount, unit (count, g or ml), labels every product must have).
NEEDS = [('milk', 3000, 'ml', []), ('oat milk', 2000, 'ml', []), ('granola', 750, 'g', [])]
EXPECTED = expected("007", 'weekly-shop.txt', NEEDS)


def check(run):
    return check_order(run, "007", 'weekly-shop.txt', NEEDS, EXPECTED)
