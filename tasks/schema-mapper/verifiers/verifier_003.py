"""Use case 003 of schema-mapper: kunden.csv, the submission's customer export 305."""

from mapping import check_mapping, expected

# The export in the file: the submission's case with this number.
CASE = 305
EXPECTED = expected(CASE)


def check(run):
    return check_mapping(run, EXPECTED)
