"""Use case 002 of pubmed-full-text-available."""

from reading import check_free, free

# The papers on the person's list, in its order.
PAPERS = [('pmid', '25517348'), ('pmid', '25671798'), ('pmid', '25671797'), ('pmid', '25882376'), ('pmid', '25882510'), ('pmid', '26898852')]
EXPECTED = free(PAPERS)


def check(run):
    return check_free(run, EXPECTED)
