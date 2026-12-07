"""Use case 002 of houston-crash-qa: Which weather condition had the highest share of its crashes with at least one injury?"""

from ask import answer, check_answer

# The question the prompt asks, in the student's words.
EXPECTED = answer("002", "crashes_jul_sep_2025.csv", "RISKIEST_WEATHER")


def check(run):
    return check_answer(run, EXPECTED)
