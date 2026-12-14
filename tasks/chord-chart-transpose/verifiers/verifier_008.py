"""Use case 008 of chord-chart-transpose: winter_coat.txt, into Fm."""

from transposed import check_chart, transpose_chart

EXPECTED = transpose_chart("008/winter_coat.txt", "Fm")


def check(run):
    return check_chart(run, EXPECTED)
