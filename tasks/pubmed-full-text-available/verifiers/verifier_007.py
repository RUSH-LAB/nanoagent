"""Use case 007 of pubmed-full-text-available: every paper on the list exists and none is free full text."""

from reading import check_free, free

# The papers on the person's list, in its order.
PAPERS = [('pmid', '13054692'), ('pmid', '9486653'), ('doi', '10.1038/227680a0')]
EXPECTED = free(PAPERS)


def check(run):
    return check_free(run, EXPECTED)
