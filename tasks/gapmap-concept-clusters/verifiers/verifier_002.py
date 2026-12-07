"""Use case 002 of gapmap-concept-clusters: the student's standard graph."""

from graph import check_clusters, cluster_lines

CONCEPTS = ['bert', 'contrastive learning', 'dense retrieval', 'few shot learning', 'in context learning', 'instruction tuning', 'knowledge distillation', 'large language model', 'machine translation', 'model compression', 'prompt engineering', 'question answering', 'retrieval augmented generation', 'rlhf', 'sentence embedding', 'summarization']  # the concepts the researcher lists
THRESHOLD = 85  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("002", CONCEPTS, THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
