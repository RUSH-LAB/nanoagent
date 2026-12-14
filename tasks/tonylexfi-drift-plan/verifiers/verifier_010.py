"""Use case 010 of tonylexfi-drift-plan: an age written as the text "null", empty comments, and a new source field."""

from drift import answer, check_answer, profile, stated

# The table's fields as the prompt states them: (name, type, nullable).
BASELINE = stated([["respondent_id", "integer", False], ["age", "integer", True], ["nps", "integer", True], ["comment", "string", True], ["completed", "boolean", False]])
EXPECTED = answer(BASELINE, profile("010", "survey_responses_export.jsonl"))


def check(run):
    return check_answer(run, EXPECTED)
