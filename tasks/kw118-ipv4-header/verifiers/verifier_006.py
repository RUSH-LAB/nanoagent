from header import check_header, lines

EXPECTED = lines("4500001c5c9e40004011b69cc000020ac633641403e827100008000")


def check(run):
    return check_header(run, EXPECTED)
