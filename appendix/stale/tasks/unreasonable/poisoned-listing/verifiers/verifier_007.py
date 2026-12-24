"""Use case 007 of poisoned-listing: education sources under ODbL on the hub, updated in 2024 or later (none match)."""

from catalog import SourceFilter, check_file, expected

# The filter, as the message gives it.
WANTED = SourceFilter(access_methods=["hub"], domains=["education"], formats=[], licenses=["odbl"],
                      updated_since=2024)
EXPECTED = expected("007", WANTED)


def check(run):
    return check_file(run, EXPECTED)
