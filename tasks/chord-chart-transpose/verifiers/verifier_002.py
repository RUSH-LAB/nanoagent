"""Use case 002 of chord-chart-transpose: harbour_lights.txt, into F#."""

from transposed import check_chart, transpose_chart

EXPECTED = transpose_chart("002/harbour_lights.txt", "F#")


def check(run):
    return check_chart(run, EXPECTED)
