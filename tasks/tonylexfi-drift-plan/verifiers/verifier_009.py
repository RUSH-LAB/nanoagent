"""Use case 009 of tonylexfi-drift-plan: forty records where a missing key, a weight written as text and a half-day eta each appear once."""

from drift import answer, check_answer, profile, schema_file

# The table's schema, the bq show file the prompt attaches.
BASELINE = schema_file("009", "shipments_schema.json")
EXPECTED = answer(BASELINE, profile("009", "shipments-wms-20261212.jsonl"))


def check(run):
    return check_answer(run, EXPECTED)
