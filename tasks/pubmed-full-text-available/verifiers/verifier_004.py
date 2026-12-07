"""Use case 004 of pubmed-full-text-available."""

from reading import check_free, free

# The papers on the person's list, in its order.
PAPERS = [('pmid', '25517706'), ('doi', '10.1056/NEJMoa1808779'), ('doi', '10.1177/0047237918762104'), ('doi', '10.1016/S0140-6736(16)30272-0'), ('doi', '10.1056/nejmoa1808779')]
EXPECTED = free(PAPERS)


def check(run):
    return check_free(run, EXPECTED)
