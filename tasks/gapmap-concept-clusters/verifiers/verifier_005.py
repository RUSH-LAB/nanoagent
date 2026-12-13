"""Use case 005 of gapmap-concept-clusters: the public-health graph."""

from graph import check_clusters, cluster_lines

CONCEPTS = ['air pollution', 'asthma', 'covid', 'health literacy', 'loneliness', 'long covid', 'mental health', 'misinformation', 'post viral fatigue', 'rural access', 'social media', 'telehealth', 'trust in science', 'vaccine hesitancy']  # the concepts the researcher lists
THRESHOLD = 60  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("005", CONCEPTS, THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
