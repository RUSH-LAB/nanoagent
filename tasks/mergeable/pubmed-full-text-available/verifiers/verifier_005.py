"""Use case 005 of pubmed-full-text-available."""

from reading import check_free, free

# The papers on the person's list, in its order.
PAPERS = [('pmid', '26551272'), ('doi', '10.1056/NEJMoa1001286'), ('doi', '10.1056/NEJMoa1600177'), ('pmid', '34491661'), ('pmid', '26551272'), ('doi', '10.1056/NEJMoa2111437')]
EXPECTED = free(PAPERS)


def check(run):
    return check_free(run, EXPECTED)
