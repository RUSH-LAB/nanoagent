"""Use case 003 of pubmed-full-text-available."""

from reading import check_free, free

# The papers on the person's list, in its order.
PAPERS = [('doi', '10.1038/nature21056'), ('doi', '10.1001/jama.2016.17216'), ('doi', '10.1109/CVPR.2016.90'), ('doi', '10.1038/s41746-018-0029-1'), ('doi', '10.1038/s41591-018-0300-7')]
EXPECTED = free(PAPERS)


def check(run):
    return check_free(run, EXPECTED)
