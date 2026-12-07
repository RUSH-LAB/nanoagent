"""Use case 004 of tonylexfi-facility-link."""

from link import check_links, link_lines

EXPECTED = link_lines("004")


def check(run):
    return check_links(run, EXPECTED)
