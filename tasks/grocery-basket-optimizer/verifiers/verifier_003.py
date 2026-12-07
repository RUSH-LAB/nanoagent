"""Use case 003 of grocery-basket-optimizer: the cheapest order from delivery-app.txt."""

from grocery import check_order, expected

# What the prompt asks for: (search, amount, unit (count, g or ml), labels every product must have).
NEEDS = [('sparkling water', 12000, 'ml', []), ('ice', 5000, 'g', [])]
EXPECTED = expected("003", 'delivery-app.txt', NEEDS)


def check(run):
    return check_order(run, "003", 'delivery-app.txt', NEEDS, EXPECTED)
