"""Use case 004 of tonylexfi-drift-plan: 0 and 1 are not booleans and true is not an integer; a new field mixing text and numbers conflicts."""

from drift import answer, check_answer, profile, stated

# The table's fields as the prompt states them: (name, type, nullable).
BASELINE = stated([["is_member", "boolean", True], ["visits", "integer", True], ["plan", "string", False], ["joined_year", "integer", True]])
EXPECTED = answer(BASELINE, profile("004", "members_export.jsonl"))


def check(run):
    return check_answer(run, EXPECTED)
