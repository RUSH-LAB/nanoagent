"""Use case 005 of pt-edgar-extractor: Ford 10-K for fiscal 2025 (EDGAR 0000037996-26-000015): oldest year first, a loss, noncontrolling interests, in millions."""

from filings import answer, check_answer

EXPECTED = answer("ford_10k.txt")  # parsed from the case's file


def check(run):
    return check_answer(run, EXPECTED)
