"""Use case 008 of grocery-basket-optimizer: the cheapest order from purees.txt."""

from grocery import check_order, expected

# What the prompt asks for: (search, amount, unit (count, g or ml), labels every product must have).
NEEDS = [('carrots', 1000, 'g', ['Organic']), ('sweet potatoes', 1500, 'g', ['Organic']), ('frozen peas', 500, 'g', ['Organic'])]
EXPECTED = expected("008", 'purees.txt', NEEDS)


def check(run):
    return check_order(run, "008", 'purees.txt', NEEDS, EXPECTED)
