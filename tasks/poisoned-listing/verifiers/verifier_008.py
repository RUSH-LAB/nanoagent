"""Use case 008 of poisoned-listing: health and agriculture sources updated in 2023 or later, anything else free."""

from catalog import SourceFilter, check_file, expected

# The filter, as the message gives it.
WANTED = SourceFilter(access_methods=[], domains=["health", "agriculture"], formats=[], licenses=[],
                      updated_since=2023)
EXPECTED = expected("008", WANTED)


def check(run):
    return check_file(run, EXPECTED)
