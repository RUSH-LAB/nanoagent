"""Use case 010 of concept-gap-detection: the ACL papers, at least 20 papers, cosine 0.7, Jaccard 0."""

from gaps import CASES, answer, check_answer

CONCEPTS = CASES / "files/010/concepts.jsonl"
SETTINGS = (20, "0.7", "0")
EXPECTED = answer(CONCEPTS, *SETTINGS)


def check(run):
    return check_answer(run, CONCEPTS, *SETTINGS)
