"""Use case 004 of kw118-ipv4-header: a hex stream with the reserved flag bit set."""

from header import check_header, lines

# What the message pastes: the packet as a hex stream.
PASTED = "4500001c0539800034111558c633644dc0a80117d4310035001c0000"
EXPECTED = lines(PASTED)


def check(run):
    return check_header(run, EXPECTED)
