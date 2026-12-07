"""Use case 001 of gapmap-concept-clusters: the student's small graph."""

from graph import check_clusters, cluster_lines

THRESHOLD = 80  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("001", THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
