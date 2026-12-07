"""Use case 003 of tonylexfi-facility-link."""

from link import check_links, link_lines

EXPECTED = link_lines("003")


def check(run):
    return check_links(run, EXPECTED)
