"""Use case 004 of concept-gap-detection: the full anthology, never in the same paper, at least 80 papers, cosine 0.7, Jaccard 0."""

from gaps import CASES, answer, check_answer

CONCEPTS = CASES / "files/004/concepts.jsonl"
SETTINGS = (80, "0.7", "0")
EXPECTED = answer(CONCEPTS, *SETTINGS)


def check(run):
    return check_answer(run, CONCEPTS, *SETTINGS)
