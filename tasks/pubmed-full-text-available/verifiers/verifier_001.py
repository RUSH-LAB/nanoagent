"""Use case 001 of pubmed-full-text-available."""

from reading import check_free, free

# The papers on the person's list, in its order.
PAPERS = [('pmid', '31995857'), ('doi', '10.1056/NEJMoa2001017'), ('doi', '10.1136/bmj.m806'), ('doi', '10.1016/S0140-6736(20)30183-5'), ('pmid', '32108495')]
EXPECTED = free(PAPERS)


def check(run):
    return check_free(run, EXPECTED)
