"""Use case 001 of catalog-every-source: health datasets in CSV or JSON updated in 2019 or later."""

from listing import answer, check_answer

# The filter the prompt states in words.
EXPECTED = answer("001/catalog_export.json", domains=["health"], formats=["csv", "json"], updated_since=2019)


def check(run):
    return check_answer(run, EXPECTED)
