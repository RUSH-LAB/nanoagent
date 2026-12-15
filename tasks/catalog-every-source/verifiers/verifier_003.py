"""Use case 003 of catalog-every-source: list every current source the person's filter matches."""

from listing import check_catalog, expected_lines, read_all, source_filter

# The filter the person asks for.
DOMAINS, FORMATS, ACCESS, LICENSES, SINCE = ([], [], ['rest', 'hub'], ['cc-by', 'cc0'], 0)
EXPECTED = expected_lines("003", source_filter(DOMAINS, FORMATS, ACCESS, LICENSES, SINCE))


def right_workspace(workspace, expected):
    read_all(workspace, DOMAINS)


def check(run):
    return check_catalog(run, "003", EXPECTED, DOMAINS)
