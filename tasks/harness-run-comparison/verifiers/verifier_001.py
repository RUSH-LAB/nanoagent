"""Use case 001 of harness-run-comparison: 1 RUSH Lab run export(s), compared against 'rush astra --variant base'."""

from compare import check_answer, summary

EXPECTED = summary("001", 'rush astra --variant base')


def check(run):
    return check_answer(run, EXPECTED)
