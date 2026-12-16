"""Use case 001 of gapmap-concept-clusters: the student's small graph."""

from graph import check_clusters, cluster_lines

CONCEPTS = ['cnn', 'computer vision', 'convolution', 'gru', 'image classification', 'lstm', 'object detection', 'rnn', 'sequence modeling', 'speech recognition']  # the concepts the researcher lists
THRESHOLD = 80  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("001", CONCEPTS, THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
