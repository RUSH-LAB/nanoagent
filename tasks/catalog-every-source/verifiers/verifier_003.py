"""Use case 003 of catalog-every-source: education datasets under CC0 updated 2023 or later, of which there are none."""

from listing import answer, check_answer

# The filter the prompt states in words.
EXPECTED = answer("003/datasets.csv", domains=["education"], licenses=["cc0"], updated_since=2023)


def check(run):
    return check_answer(run, EXPECTED)
