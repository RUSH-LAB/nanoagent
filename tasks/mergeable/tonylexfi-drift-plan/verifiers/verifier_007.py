"""Use case 007 of tonylexfi-drift-plan: fields renamed with capitals and a leading underscore, sorted by plain character order."""

from drift import answer, check_answer, profile, stated

# The table's fields as the prompt states them: (name, type, nullable).
BASELINE = stated([["contact_id", "integer", False], ["full_name", "string", False], ["email", "string", True], ["opted_in", "boolean", True], ["lifetime_value", "number", True]])
EXPECTED = answer(BASELINE, profile("007", "contacts_sync_20261213.jsonl"))


def check(run):
    return check_answer(run, EXPECTED)
