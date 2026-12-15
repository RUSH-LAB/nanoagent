"""Use case 006 of catalog-every-source: list every current source the person's filter matches."""

from listing import check_catalog, expected_lines, read_all, source_filter

# The filter the person asks for.
DOMAINS, FORMATS, ACCESS, LICENSES, SINCE = (['climate', 'energy'], [], ['file'], ['cc-by', 'cc0', 'odbl'], 2023)
EXPECTED = expected_lines("006", source_filter(DOMAINS, FORMATS, ACCESS, LICENSES, SINCE))


def right_workspace(workspace, expected):
    read_all(workspace, DOMAINS)


def check(run):
    return check_catalog(run, "006", EXPECTED, DOMAINS)
