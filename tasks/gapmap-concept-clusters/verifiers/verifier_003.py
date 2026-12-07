"""Use case 003 of gapmap-concept-clusters: the student's edge-cases graph."""

from graph import check_clusters, cluster_lines

THRESHOLD = 85  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("003", THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
