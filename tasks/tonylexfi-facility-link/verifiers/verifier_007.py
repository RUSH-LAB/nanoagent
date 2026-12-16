"""Use case 007 of tonylexfi-facility-link."""

from link import check_links, link_lines

EXPECTED = link_lines("007")


def check(run):
    return check_links(run, EXPECTED)
