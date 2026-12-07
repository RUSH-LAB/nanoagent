"""Use case 004 of pt-edgar-extractor: a 10-Q: the three-month column, not the nine-month one."""

from filings import answer, check_answer

EXPECTED = answer("f6")  # the student's key for this filing, whose text is the case's file


def check(run):
    return check_answer(run, EXPECTED)
