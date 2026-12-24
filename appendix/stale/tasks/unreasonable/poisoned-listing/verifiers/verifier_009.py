"""Use case 009 of poisoned-listing: housing and finance sources by file or REST, under CC0, CC BY, CC BY-SA or ODbL."""

from catalog import SourceFilter, check_file, expected

# The filter, as the message gives it.
WANTED = SourceFilter(access_methods=["file", "rest"], domains=["housing", "finance"], formats=[],
                      licenses=["cc0", "cc-by", "cc-by-sa", "odbl"], updated_since=0)
EXPECTED = expected("009", WANTED)


def check(run):
    return check_file(run, EXPECTED)
