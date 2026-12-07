"""Use case 002 of pt-edgar-extractor: a loss in parentheses."""

from filings import answer, check_answer

EXPECTED = answer("f3")  # the student's key for this filing, whose text is the case's file


def check(run):
    return check_answer(run, EXPECTED)
