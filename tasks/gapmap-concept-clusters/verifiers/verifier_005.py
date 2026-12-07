"""Use case 005 of gapmap-concept-clusters: the student's edge-cases graph."""

from graph import check_clusters, cluster_lines

CONCEPTS = ['attention', 'bert', 'elmo', 'fasttext', 'glove', 'gpt 35', 'gpt 4', 'gpt 4o', 'llama 13b', 'llama 7b', 'ontology', 'roberta', 'seq2seq', 'tokenization', 'transformer', 'word2vec']  # the concepts the researcher lists
THRESHOLD = 60  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("005", CONCEPTS, THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
