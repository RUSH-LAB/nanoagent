"""Use case 001 of tonylexfi-drift-plan: the standard case: a widened integer, a mixed string, an active flag missing from one record."""

from drift import answer, check_answer, profile, stated

# The table's fields as the prompt states them: (name, type, nullable).
BASELINE = stated([["id", "integer", False], ["load", "integer", True], ["region", "string", True], ["active", "boolean", False], ["notes", "string", True], ["site_code", "string", False]])
EXPECTED = answer(BASELINE, profile("001", "meter-batch-0412.jsonl"))


def check(run):
    return check_answer(run, EXPECTED)
