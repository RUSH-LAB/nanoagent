"""Use case 007 of chord-chart-transpose: night_ferry.txt, into F#."""

from transposed import check_chart, transpose_chart

EXPECTED = transpose_chart("007/night_ferry.txt", "F#")


def check(run):
    return check_chart(run, EXPECTED)
