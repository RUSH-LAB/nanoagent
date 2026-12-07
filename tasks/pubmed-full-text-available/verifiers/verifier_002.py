"""Use case 002 of pubmed-full-text-available."""

from reading import check_free, free

# The papers on the person's list, in its order.
PAPERS = [('doi', '10.1056/NEJMoa1411587'), ('pmid', '25671798'), ('pmid', '25671797'), ('doi', '10.1056/NEJMoa1415061'), ('doi', '10.1056/NEJMoa1503780'), ('pmid', '26898852'), ('doi', '10.1161/STROKEAHA.116.015166')]
EXPECTED = free(PAPERS)


def check(run):
    return check_free(run, EXPECTED)
