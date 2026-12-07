"""Use case 005 of tonylexfi-drift-plan: nulls in a required column win over its type conflict, and a missing key is a null."""

from drift import answer, check_answer, profile, schema_file

# The table's schema, the bq show file the prompt attaches.
BASELINE = schema_file("005", "ledger_schema.json")
EXPECTED = answer(BASELINE, profile("005", "bank-feed-1201.jsonl"))


def check(run):
    return check_answer(run, EXPECTED)
