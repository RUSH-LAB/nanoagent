"""Use case 006 of tonylexfi-drift-plan: INT64, FLOAT and BOOL types, a reading written with an exponent, and a nullable field sent only as nulls."""

from drift import answer, check_answer, profile, schema_file

# The table's schema, the bq show file the prompt attaches.
BASELINE = schema_file("006", "readings_schema.json")
EXPECTED = answer(BASELINE, profile("006", "gateway-readings-0615.jsonl"))


def check(run):
    return check_answer(run, EXPECTED)
