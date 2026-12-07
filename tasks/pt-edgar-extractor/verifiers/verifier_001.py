"""Use case 001 of pt-edgar-extractor: Chipotle Mexican Grill 10-K for fiscal 2025 (EDGAR 0001058090-26-000009): balance sheet, then the income statement in thousands, revenue lines above their total."""

from filings import answer, check_answer

EXPECTED = answer("chipotle_10k_2025.txt")  # parsed from the case's file


def check(run):
    return check_answer(run, EXPECTED)
