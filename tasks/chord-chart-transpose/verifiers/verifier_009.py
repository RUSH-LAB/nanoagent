"""Use case 009 of chord-chart-transpose: late_bloom.txt, into E."""

from transposed import check_chart, transpose_chart

EXPECTED = transpose_chart("009/late_bloom.txt", "E")


def check(run):
    return check_chart(run, EXPECTED)
