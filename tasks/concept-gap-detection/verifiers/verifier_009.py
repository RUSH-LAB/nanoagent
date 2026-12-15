"""Use case 009 of concept-gap-detection: the COLING papers, at least 10 papers, cosine 0.85, Jaccard 0.05."""

from gaps import CASES, answer, check_answer

CONCEPTS = CASES / "files/009/concepts.jsonl"
SETTINGS = (10, "0.85", "0.05")
EXPECTED = answer(CONCEPTS, *SETTINGS)


def check(run):
    return check_answer(run, CONCEPTS, *SETTINGS)
