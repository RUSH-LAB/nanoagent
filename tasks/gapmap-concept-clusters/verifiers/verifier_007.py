"""Use case 007 of gapmap-concept-clusters: two merged GapMap runs."""

from graph import check_clusters, cluster_lines

CONCEPTS = ['academic integrity', 'dashboards', 'feedback literacy', 'formative assessment', 'gamification', 'learning analytics', 'metacognition', 'motivation', 'peer assessment', 'self regulated learning']  # the concepts the researcher lists
THRESHOLD = 70  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("007", CONCEPTS, THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
