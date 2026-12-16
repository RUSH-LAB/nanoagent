"""Use case 006 of chord-chart-transpose: porch_light.txt, into Gb."""

from transposed import check_chart, transpose_chart

EXPECTED = transpose_chart("006/porch_light.txt", "Gb")


def check(run):
    return check_chart(run, EXPECTED)
