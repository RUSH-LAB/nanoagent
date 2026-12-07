"""Use case 001 of chord-chart-transpose: long_way_home.txt, into Eb."""

from transposed import check_chart, transpose_chart

EXPECTED = transpose_chart("001/long_way_home.txt", "Eb")


def check(run):
    return check_chart(run, EXPECTED)
