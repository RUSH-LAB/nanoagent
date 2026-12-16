"""Use case 009 of pubmed-full-text-available: the same DOI in another spelling is one entry, and only the CRISPR paper is free full text."""

from reading import check_free, free

# The papers on the person's list, in its order.
PAPERS = [('doi', '10.1038/227680a0'), ('doi', '10.1126/science.1225829'), ('doi', '10.1038/227680A0')]
EXPECTED = free(PAPERS)


def check(run):
    return check_free(run, EXPECTED)
