"""Use case 002 of kw118-ipv4-header: a hex stream copied from Wireshark, its checksum corrupted."""

from header import check_header, lines

# What the message pastes: the packet as a hex stream.
PASTED = "45000024b3e240008006acc8c0a801178efa486ee1a201bb5f3c2a910000000050022000"
EXPECTED = lines(PASTED)


def check(run):
    return check_header(run, EXPECTED)
