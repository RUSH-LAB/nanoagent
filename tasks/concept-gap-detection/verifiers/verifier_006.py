"""Use case 006 of concept-gap-detection: the LREC papers, at least 12 papers, cosine 0.7, Jaccard 0.01."""

from gaps import CASES, answer, check_answer

CONCEPTS = CASES / "files/006/concepts.jsonl"
SETTINGS = (12, "0.7", "0.01")
EXPECTED = answer(CONCEPTS, *SETTINGS)


def check(run):
    return check_answer(run, CONCEPTS, *SETTINGS)
