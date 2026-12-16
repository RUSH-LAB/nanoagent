"""Use case 010 of houston-crash-qa: How many fatal crashes on BW-8 in fog at night? (zero)"""

from ask import answer, check_answer

# The question the prompt asks, in the student's words.
EXPECTED = answer("010", "beltway_crash_records_2024.csv", "FATAL_FOG_BW8_NIGHT")


def check(run):
    return check_answer(run, EXPECTED)
