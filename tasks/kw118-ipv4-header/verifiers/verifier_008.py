from header import check_header, lines

EXPECTED = lines("440000180efa000040110000c0000201c63364020035003500080000")


def check(run):
    return check_header(run, EXPECTED)
