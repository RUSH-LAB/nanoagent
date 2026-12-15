"""Use case 006 of pubmed-full-text-available: a PMID PubMed has no record of, a record that is not free, and one that is."""

from reading import check_free, free

# The papers on the person's list, in its order.
PAPERS = [('pmid', '99999999'), ('pmid', '1234567'), ('pmid', '31995857')]
EXPECTED = free(PAPERS)


def check(run):
    return check_free(run, EXPECTED)
