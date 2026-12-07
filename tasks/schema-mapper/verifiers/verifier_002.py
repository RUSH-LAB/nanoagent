"""Use case 002 of schema-mapper: crm_dump.csv, the submission's customer export 117."""

from mapping import check_mapping, expected

# The export in the file: the submission's case with this number.
CASE = 117
EXPECTED = expected(CASE)


def check(run):
    return check_mapping(run, EXPECTED)
