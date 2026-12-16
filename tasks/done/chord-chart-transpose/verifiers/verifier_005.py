"""Use case 005 of chord-chart-transpose: saltwater.txt, into Ab."""

from transposed import check_chart, transpose_chart

EXPECTED = transpose_chart("005/saltwater.txt", "Ab")


def check(run):
    return check_chart(run, EXPECTED)
