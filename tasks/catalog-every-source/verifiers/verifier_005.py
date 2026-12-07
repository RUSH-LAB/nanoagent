"""Use case 005 of catalog-every-source: transport and finance sources in XML updated 2015 or later."""

from listing import answer, check_answer

# The filter the prompt states in words.
EXPECTED = answer("005/catalog.csv", domains=["transport", "finance"], formats=["xml"], updated_since=2015)


def check(run):
    return check_answer(run, EXPECTED)
