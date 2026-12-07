"""Use case 005 of dns-zone-resolution-simulator: the lookups its prompt asks for, against lab.example.zone."""

from zone import check_lines, expected

# The lookups the prompt asks for, in its order: (type, name).
LOOKUPS = [('A', 'db.lab.example'), ('AAAA', 'db1.eu.lab.example'), ('A', 'printer.lab.example'), ('AAAA', 'nas.lab.example'), ('A', 'gw.eu.lab.example')]
EXPECTED = expected("005", 'lab.example.zone', LOOKUPS)


def check(run):
    return check_lines(run, EXPECTED)
