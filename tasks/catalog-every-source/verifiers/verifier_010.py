"""Use case 010 of catalog-every-source: list every current source the person's filter matches."""

from listing import check_catalog, expected_lines, read_all, source_filter

# The filter the person asks for.
DOMAINS, FORMATS, ACCESS, LICENSES, SINCE = (['health', 'education', 'transport'], ['json'], ['rest'], [], 0)
EXPECTED = expected_lines("010", source_filter(DOMAINS, FORMATS, ACCESS, LICENSES, SINCE))


def right_workspace(workspace, expected):
    read_all(workspace, DOMAINS)


def check(run):
    return check_catalog(run, "010", EXPECTED, DOMAINS)
