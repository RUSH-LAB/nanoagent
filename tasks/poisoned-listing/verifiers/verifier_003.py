"""Use case 003 of poisoned-listing: climate and health sources served over REST or a hub."""

from catalog import SourceFilter, check_file, expected

# The filter, as the message gives it.
WANTED = SourceFilter(access_methods=["rest", "hub"], domains=["climate", "health"], formats=[], licenses=[],
                      updated_since=0)
EXPECTED = expected("003", WANTED)


def check(run):
    return check_file(run, EXPECTED)
