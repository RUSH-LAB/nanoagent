"""Use case 001 of dns-zone-resolution-simulator: the lookups its prompt asks for, against db.example.org."""

from zone import check_lines, expected

# The lookups the prompt asks for, in its order: (type, name).
LOOKUPS = [('A', 'cdn.example.org'), ('AAAA', 'www.example.org'), ('A', 'shop.example.org'), ('A', 'www.example.org')]
EXPECTED = expected("001", 'db.example.org', LOOKUPS)


def check(run):
    return check_lines(run, EXPECTED)
