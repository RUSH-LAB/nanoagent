"""Use case 003 of pt-edgar-extractor: Netflix 10-K for fiscal 2025 (EDGAR 0001065280-26-000034): the statements of operations and comprehensive income only, no balance sheet."""

from filings import answer, check_answer

EXPECTED = answer("netflix_10k_excerpt.txt")  # parsed from the case's file


def check(run):
    return check_answer(run, EXPECTED)
