"""Use case 010 of pubmed-full-text-available: the GeneReviews chapters are free full text and are not in PubMed Central. The old paper is not free."""

from reading import check_free, free

# The papers on the person's list, in its order.
PAPERS = [('pmid', '29595935'), ('pmid', '1234567'), ('pmid', '29927566')]
EXPECTED = free(PAPERS)


def check(run):
    return check_free(run, EXPECTED)
