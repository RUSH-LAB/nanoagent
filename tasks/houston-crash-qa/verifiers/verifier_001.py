"""Use case 001 of houston-crash-qa: Which road had the most serious or fatal crashes?"""

from ask import answer, check_answer

# The question the prompt asks, in the student's words.
EXPECTED = answer("001", "freeway_crashes_2025H1.csv", "WORST_ROAD")


def check(run):
    return check_answer(run, EXPECTED)
