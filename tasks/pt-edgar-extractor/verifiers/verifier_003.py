"""Use case 003 of pt-edgar-extractor: no balance sheet, so total assets is none."""

from filings import answer, check_answer

EXPECTED = answer("f5")  # the student's key for this filing, whose text is the case's file


def check(run):
    return check_answer(run, EXPECTED)
