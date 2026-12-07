"""Use case 001 of concept-gap-detection: a sample, a loose Jaccard, at least 10 papers, cosine 0.8, Jaccard 0.03."""

from gaps import CASES, answer, check_answer

CONCEPTS = CASES / "files/001/concepts.jsonl"
SETTINGS = (10, "0.8", "0.03")
EXPECTED = answer(CONCEPTS, *SETTINGS)


def check(run):
    return check_answer(run, CONCEPTS, *SETTINGS)
