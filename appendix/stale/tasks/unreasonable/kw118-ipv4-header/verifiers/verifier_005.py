"""Use case 005 of kw118-ipv4-header: the second fragment of a large ping."""

from header import check_header, from_pcap, lines

EXPECTED = lines(from_pcap("005", "frag.pcap"))


def check(run):
    return check_header(run, EXPECTED)
