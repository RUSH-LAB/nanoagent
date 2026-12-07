"""Use case 002 of catalog-every-source: energy and climate sources over REST or file download, not proprietary, updated 2020 or later."""

from listing import answer, check_answer

# The filter the prompt states in words.
EXPECTED = answer("002/catalog_export.csv", domains=["energy", "climate"], access_methods=["rest", "file"], licenses=["cc-by", "cc0", "odbl"], updated_since=2020)


def check(run):
    return check_answer(run, EXPECTED)
