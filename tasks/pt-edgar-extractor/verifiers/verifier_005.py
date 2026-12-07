"""Use case 005 of pt-edgar-extractor: a 10-K in millions with the years in reverse order."""

from filings import answer, check_answer

EXPECTED = answer("f2")  # the student's key for this filing, whose text is the case's file


def check(run):
    return check_answer(run, EXPECTED)
