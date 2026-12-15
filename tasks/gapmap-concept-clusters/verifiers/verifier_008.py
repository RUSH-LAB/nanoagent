"""Use case 008 of gapmap-concept-clusters: pairs at the cutoff and one below it."""

from graph import check_clusters, cluster_lines

CONCEPTS = ['crop yield prediction', 'drought monitoring', 'farm management software', 'irrigation scheduling', 'ndvi', 'pest detection', 'precision agriculture', 'satellite imagery', 'smallholder farmers', 'soil moisture']  # the concepts the researcher lists
THRESHOLD = 75  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("008", CONCEPTS, THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
