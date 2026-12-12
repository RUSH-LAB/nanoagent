"""Use case 002 of concept-gap-detection: EMNLP 2023, at least 10 papers, cosine 0.7, Jaccard 0.025: natural language inference and natural language understanding share 1 of 40 papers, a Jaccard exactly at the setting, which counts."""

from gaps import CASES, answer, check_answer

WORKS = [CASES / "files/002/openalex-emnlp-2023.jsonl"]
SETTINGS = (10, "0.7", "0.025")
EXPECTED = answer(WORKS, *SETTINGS)


def check(run):
    return check_answer(run, EXPECTED)
