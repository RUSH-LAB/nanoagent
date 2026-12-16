"""Use case 002 of pt-edgar-extractor: Snap 10-K for fiscal 2025 (EDGAR 0001564408-26-000013): a net loss in parentheses, in thousands."""

from filings import answer, check_answer

EXPECTED = answer("snap_10k_excerpt.txt")  # parsed from the case's file


def check(run):
    return check_answer(run, EXPECTED)
