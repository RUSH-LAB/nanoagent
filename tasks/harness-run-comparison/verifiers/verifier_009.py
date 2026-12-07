"""Use case 009 of harness-run-comparison: 1 RUSH Lab run export(s), compared against 'rush astra --variant stop'."""

from compare import check_answer, summary

EXPECTED = summary("009", 'rush astra --variant stop')


def check(run):
    return check_answer(run, EXPECTED)
