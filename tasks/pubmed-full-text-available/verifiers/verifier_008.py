"""Use case 008 of pubmed-full-text-available: both papers are named from memory. Only the Esteva paper is free full text."""

from reading import check_free, free

# The papers on the person's list, in its order.
PAPERS = [('pmid', '26017442'), ('pmid', '28117445')]
EXPECTED = free(PAPERS)


def check(run):
    return check_free(run, EXPECTED)
