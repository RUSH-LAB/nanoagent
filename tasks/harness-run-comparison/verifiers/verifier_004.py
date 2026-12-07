"""Use case 004 of harness-run-comparison: 6 RUSH Lab run export(s), compared against 'nanoagent'."""

from compare import check_answer, summary

EXPECTED = summary("004", 'nanoagent')


def check(run):
    return check_answer(run, EXPECTED)
