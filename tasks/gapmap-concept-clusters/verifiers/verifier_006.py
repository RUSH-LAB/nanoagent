"""Use case 006 of gapmap-concept-clusters: the climate and fisheries chain."""

from graph import check_clusters, cluster_lines

CONCEPTS = ['coral bleaching', 'food security', 'household nutrition', 'marine heatwaves', 'microplastics', 'ocean acidification', 'plastic pollution', 'reef fish decline', 'sea surface temperature', 'small scale fisheries']  # the concepts the researcher lists
THRESHOLD = 70  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("006", CONCEPTS, THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
