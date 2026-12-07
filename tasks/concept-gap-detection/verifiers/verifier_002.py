"""Use case 002 of concept-gap-detection: a sample, at least 14 papers, cosine 0.8, Jaccard 0.02: machine translation and
machine translation evaluation are a nested pair, and neural and unsupervised machine translation fall just under 0.8."""

from gaps import CASES, answer, check_answer

CONCEPTS = CASES / "files/002/concepts.jsonl"
SETTINGS = (14, "0.8", "0.02")
EXPECTED = answer(CONCEPTS, *SETTINGS)


def check(run):
    return check_answer(run, CONCEPTS, *SETTINGS)
