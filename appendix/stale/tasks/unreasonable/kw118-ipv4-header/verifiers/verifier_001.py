"""Use case 001 of kw118-ipv4-header: an IGMP report with a Router Alert option, checksum right."""

from header import check_header, from_pcap, lines

EXPECTED = lines(from_pcap("001", "capture.pcap"))


def check(run):
    return check_header(run, EXPECTED)
