"""Use case 004 of schema-mapper: export_2025.csv, the submission's customer export 588."""

from mapping import check_mapping, expected

# The export in the file: the submission's case with this number.
CASE = 588
EXPECTED = expected(CASE)


def check(run):
    return check_mapping(run, EXPECTED)
