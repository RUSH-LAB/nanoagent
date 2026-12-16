"""Use case 004 of pt-edgar-extractor: Uber 10-Q for the quarter ended September 30, 2025 (EDGAR 0001543151-25-000033): oldest period first, three- and nine-month columns, noncontrolling interests, in millions."""

from filings import answer, check_answer

EXPECTED = answer("uber_10q_q3_2025.txt")  # parsed from the case's file


def check(run):
    return check_answer(run, EXPECTED)
