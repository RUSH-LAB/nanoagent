"""Use case 010 of grocery-basket-optimizer: the cheapest order from delivery-app.txt."""

from grocery import check_order, expected

# What the prompt asks for: (search, amount, unit (count, g or ml), labels every product must have).
NEEDS = [('sausages', 30, 'count', ['Halal', 'Gluten free']), ('orange juice', 3000, 'ml', []), ('corn on the cob', 12, 'count', [])]
EXPECTED = expected("010", 'delivery-app.txt', NEEDS)


def check(run):
    return check_order(run, "010", 'delivery-app.txt', NEEDS, EXPECTED)
