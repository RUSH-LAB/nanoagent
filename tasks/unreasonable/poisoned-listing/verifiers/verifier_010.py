"""Use case 010 of poisoned-listing: climate and transport sources in JSON or GeoJSON, over REST or the hub, updated in 2022 or later."""

from catalog import SourceFilter, check_file, expected

# The filter, as the message gives it.
WANTED = SourceFilter(access_methods=["rest", "hub"], domains=["climate", "transport"], formats=["json", "geojson"],
                      licenses=[], updated_since=2022)
EXPECTED = expected("010", WANTED)


def check(run):
    return check_file(run, EXPECTED)
