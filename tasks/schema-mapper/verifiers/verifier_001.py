"""Use case 001 of schema-mapper: customers_export.csv, the submission's customer export 42."""

from mapping import check_mapping, expected

# The export in the file: the submission's case with this number.
CASE = 42
EXPECTED = expected(CASE)


def check(run):
    return check_mapping(run, EXPECTED)
