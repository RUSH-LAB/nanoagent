from header import check_header, from_pcap, lines

EXPECTED = lines(from_pcap("010", "multicast.pcap"))


def check(run):
    return check_header(run, EXPECTED)
