"""Use case 002 of tonylexfi-drift-plan: a field bq lists without a mode is nullable, a NUMERIC field takes whole amounts."""

from drift import answer, check_answer, profile, schema_file

# The table's schema, the bq show file the prompt attaches.
BASELINE = schema_file("002", "orders_schema.json")
EXPECTED = answer(BASELINE, profile("002", "orders-20261130.jsonl"))


def check(run):
    return check_answer(run, EXPECTED)
