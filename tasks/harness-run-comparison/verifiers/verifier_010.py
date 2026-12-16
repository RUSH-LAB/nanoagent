"""Use case 010 of harness-run-comparison: 6 RUSH Lab run export(s), compared against 'nanoagent'."""

from compare import check_answer, summary

EXPECTED = summary("010", 'nanoagent')


def check(run):
    return check_answer(run, EXPECTED)
