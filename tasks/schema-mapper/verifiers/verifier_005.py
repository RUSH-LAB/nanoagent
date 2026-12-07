"""Use case 005 of schema-mapper: clientes.csv, the submission's customer export 903."""

from mapping import check_mapping, expected

# The export in the file: the submission's case with this number.
CASE = 903
EXPECTED = expected(CASE)


def check(run):
    return check_mapping(run, EXPECTED)
