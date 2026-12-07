"""Use case 004 of gapmap-concept-clusters: the student's standard graph."""

from graph import check_clusters, cluster_lines

THRESHOLD = 70  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("004", THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
