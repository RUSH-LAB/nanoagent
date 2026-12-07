"""Use case 004 of catalog-every-source: every dataset under CC0, any subject or year."""

from listing import answer, check_answer

# The filter the prompt states in words.
EXPECTED = answer("004/catalog_export.json", licenses=["cc0"])


def check(run):
    return check_answer(run, EXPECTED)
