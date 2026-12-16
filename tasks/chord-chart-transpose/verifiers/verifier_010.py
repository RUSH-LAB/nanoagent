"""Use case 010 of chord-chart-transpose: saint_clair_street.txt, into F."""

from transposed import check_chart, transpose_chart

EXPECTED = transpose_chart("010/saint_clair_street.txt", "F")


def check(run):
    return check_chart(run, EXPECTED)
