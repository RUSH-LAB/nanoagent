"""Use case 002 of concept-gap-detection: a sample, strict settings, at least 80 papers, cosine 0.8, Jaccard 0.01."""

from gaps import CASES, answer, check_answer

CONCEPTS = CASES / "files/002/concepts.jsonl"
SETTINGS = (80, "0.8", "0.01")
EXPECTED = answer(CONCEPTS, *SETTINGS)


def check(run):
    return check_answer(run, CONCEPTS, *SETTINGS)
