"""Use case 005 of gapmap-concept-normalize: three papers told in the prompt, plurals merged."""

from concepts import check_file, cleaned, synonyms

# The papers and their keywords, as the prompt tells them.
PAPERS = [
    {"paper_id": "1", "keywords": ["Knowledge Graphs", "KGs", "Entity Linking"]},
    {"paper_id": "2", "keywords": ["Knowledge Graph", "Question Answering", "Analyses"]},
    {"paper_id": "3", "keywords": ["Entity-Linking", "Biases", "Classes"]},
]
EXPECTED = {"concepts.csv": cleaned(PAPERS, synonyms("005"), True)}


def check(run):
    return check_file(run, EXPECTED)
