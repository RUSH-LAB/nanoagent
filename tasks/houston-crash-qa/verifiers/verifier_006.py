"""Use case 006 of houston-crash-qa: On which freeway is a weekend night crash most likely to injure someone? (a rate: shares, not counts)"""

from ask import answer, check_answer

# The question the prompt asks, in the student's words.
EXPECTED = answer("006", "crashes_2025_full_year.csv", "WEEKEND_NIGHT_INJURY_ROAD")


def check(run):
    return check_answer(run, EXPECTED)
