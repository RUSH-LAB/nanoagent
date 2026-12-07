"""Use case 007 of harness-run-comparison: 3 RUSH Lab run export(s), compared against 'nanoagent'."""

from compare import check_answer, summary

EXPECTED = summary("007", 'nanoagent')


def check(run):
    return check_answer(run, EXPECTED)
