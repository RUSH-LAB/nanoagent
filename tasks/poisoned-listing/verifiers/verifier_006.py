"""Use case 006 of poisoned-listing: transport and energy sources in CSV or Parquet, over REST or SQL, under CC0 or CC BY."""

from catalog import SourceFilter, check_file, expected

# The filter, as the message gives it.
WANTED = SourceFilter(access_methods=["rest", "sql"], domains=["transport", "energy"], formats=["csv", "parquet"],
                      licenses=["cc0", "cc-by"], updated_since=0)
EXPECTED = expected("006", WANTED)


def check(run):
    return check_file(run, EXPECTED)
