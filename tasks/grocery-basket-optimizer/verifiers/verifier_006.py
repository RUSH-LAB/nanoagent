"""Use case 006 of grocery-basket-optimizer: the cheapest order from gluten-free.txt."""

from grocery import check_order, expected

# What the prompt asks for: (search, amount, unit (count, g or ml), labels every product must have).
NEEDS = [('pasta', 1000, 'g', ['Gluten free']), ('soy sauce', 250, 'ml', ['Gluten free']), ('plain flour', 1500, 'g', ['Gluten free'])]
EXPECTED = expected("006", 'gluten-free.txt', NEEDS)


def check(run):
    return check_order(run, "006", 'gluten-free.txt', NEEDS, EXPECTED)
