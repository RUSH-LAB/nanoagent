"""Use case 007 of concept-gap-detection: the EMNLP papers, at least 40 papers, cosine 0.7, Jaccard 0.005."""

from gaps import CASES, answer, check_answer

CONCEPTS = CASES / "files/007/concepts.jsonl"
SETTINGS = (40, "0.7", "0.005")
EXPECTED = answer(CONCEPTS, *SETTINGS)


def check(run):
    return check_answer(run, CONCEPTS, *SETTINGS)
