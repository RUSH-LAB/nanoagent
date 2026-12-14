"""Use case 008 of concept-gap-detection: the workshops papers, at least 30 papers, cosine 0.72, Jaccard 0.01."""

from gaps import CASES, answer, check_answer

CONCEPTS = CASES / "files/008/concepts.jsonl"
SETTINGS = (30, "0.72", "0.01")
EXPECTED = answer(CONCEPTS, *SETTINGS)


def check(run):
    return check_answer(run, CONCEPTS, *SETTINGS)
