"""Use case 004 of chord-chart-transpose: paper_moon_waltz.txt, into B."""

from transposed import check_chart, transpose_chart

EXPECTED = transpose_chart("004/paper_moon_waltz.txt", "B")


def check(run):
    return check_chart(run, EXPECTED)
