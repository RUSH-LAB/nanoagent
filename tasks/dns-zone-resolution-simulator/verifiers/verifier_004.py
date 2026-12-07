"""Use case 004 of dns-zone-resolution-simulator: the lookups its prompt asks for, against shop.example.com.db."""

from zone import check_lines, expected

# The lookups the prompt asks for, in its order: (type, name).
LOOKUPS = [('A', 'store.shop.example.com'), ('A', 'pay.shop.example.com'), ('AAAA', 'edge.shop.example.com')]
EXPECTED = expected("004", 'shop.example.com.db', LOOKUPS)


def check(run):
    return check_lines(run, EXPECTED)
