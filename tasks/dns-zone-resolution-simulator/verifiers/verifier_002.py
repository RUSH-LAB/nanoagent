"""Use case 002 of dns-zone-resolution-simulator: the lookups its prompt asks for, against corp.example.net.zone."""

from zone import check_lines, expected

# The lookups the prompt asks for, in its order: (type, name).
LOOKUPS = [('A', 'webmail.corp.example.net'), ('A', 'intranet.corp.example.net'), ('AAAA', 'webmail.corp.example.net'), ('AAAA', 'vpn.corp.example.net'), ('A', 'old.corp.example.net')]
EXPECTED = expected("002", 'corp.example.net.zone', LOOKUPS)


def check(run):
    return check_lines(run, EXPECTED)
