"""Use case 002 of harness-run-comparison: 3 RUSH Lab run export(s), compared against 'rush astra --variant base'."""

from compare import check_answer, summary

EXPECTED = summary("002", 'rush astra --variant base')


def check(run):
    return check_answer(run, EXPECTED)
