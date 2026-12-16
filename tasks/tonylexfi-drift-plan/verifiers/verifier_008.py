"""Use case 008 of tonylexfi-drift-plan: BIGNUMERIC and BOOL types, a required field sent only as nulls, booleans in quotes."""

from drift import answer, check_answer, profile, schema_file

# The table's schema, the bq show file the prompt attaches.
BASELINE = schema_file("008", "payroll_schema.json")
EXPECTED = answer(BASELINE, profile("008", "payroll-cycle-24.jsonl"))


def check(run):
    return check_answer(run, EXPECTED)
