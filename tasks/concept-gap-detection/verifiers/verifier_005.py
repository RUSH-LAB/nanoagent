"""Use case 005 of concept-gap-detection: the full anthology, rarer concepts, at least 20 papers, cosine 0.8, Jaccard 0.005."""

from gaps import CASES, answer, check_answer

CONCEPTS = CASES / "files/005/concepts.jsonl"
SETTINGS = (20, "0.8", "0.005")
EXPECTED = answer(CONCEPTS, *SETTINGS)


def check(run):
    return check_answer(run, CONCEPTS, *SETTINGS)
