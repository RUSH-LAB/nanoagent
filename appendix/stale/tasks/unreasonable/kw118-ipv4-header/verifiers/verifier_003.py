"""Use case 003 of kw118-ipv4-header: a 40-byte header captured with a 32-byte snap length."""

from header import check_header, from_pcap, lines

EXPECTED = lines(from_pcap("003", "vpn_trace.pcap"))


def check(run):
    return check_header(run, EXPECTED)
