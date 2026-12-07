"""Use case 001 of pt-edgar-extractor: a 10-K in thousands."""

from filings import answer, check_answer

EXPECTED = answer("f1")  # the student's key for this filing, whose text is the case's file


def check(run):
    return check_answer(run, EXPECTED)
