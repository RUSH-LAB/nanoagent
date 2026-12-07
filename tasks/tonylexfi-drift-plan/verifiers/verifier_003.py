"""Use case 003 of tonylexfi-drift-plan: a whole number written as 12.0 is a number, so the integer column widens; an all-null nullable column is compatible."""

from drift import answer, check_answer, profile, schema_file

# The table's schema, the bq show file the prompt attaches.
BASELINE = schema_file("003", "events_schema.json")
EXPECTED = answer(BASELINE, profile("003", "events-2026-12-02.jsonl"))


def check(run):
    return check_answer(run, EXPECTED)
