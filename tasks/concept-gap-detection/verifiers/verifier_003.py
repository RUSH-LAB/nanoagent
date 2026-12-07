"""Use case 003 of concept-gap-detection: the full anthology, an advisor's settings, at least 50 papers, cosine 0.8, Jaccard 0.02."""

from gaps import CASES, answer, check_answer

CONCEPTS = CASES / "files/003/concepts.jsonl"
SETTINGS = (50, "0.8", "0.02")
EXPECTED = answer(CONCEPTS, *SETTINGS)


def check(run):
    return check_answer(run, CONCEPTS, *SETTINGS)
