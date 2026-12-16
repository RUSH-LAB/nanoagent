"""Use case 003 of chord-chart-transpose: cold_water_blues.txt, into Bm."""

from transposed import check_chart, transpose_chart

EXPECTED = transpose_chart("003/cold_water_blues.txt", "Bm")


def check(run):
    return check_chart(run, EXPECTED)
