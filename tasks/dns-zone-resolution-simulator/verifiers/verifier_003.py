"""Use case 003 of dns-zone-resolution-simulator: the lookups its prompt asks for, against v6.example.zone."""

from zone import check_lines, expected

# The lookups the prompt asks for, in its order: (type, name).
LOOKUPS = [('AAAA', 'www.v6.example'), ('A', 'www.v6.example'), ('AAAA', 'api.v6.example')]
EXPECTED = expected("003", 'v6.example.zone', LOOKUPS)


def check(run):
    return check_lines(run, EXPECTED)
