"""Use case 010 of gapmap-concept-clusters: a high cutoff where few pairs survive."""

from graph import check_clusters, cluster_lines

CONCEPTS = ['dopamine', 'entorhinal cortex', 'episodic memory', 'grid cells', 'hippocampus', 'memory consolidation', 'optogenetics', 'place cells', 'prefrontal cortex', 'reward prediction error', 'sleep spindles', 'spatial memory', 'working memory']  # the concepts the researcher lists
THRESHOLD = 92  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("010", CONCEPTS, THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
