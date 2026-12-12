"""Use case 002 of concept-gap-detection: EMNLP 2023, at least 10 papers, cosine 0.75, Jaccard 0.05: no gap, since every close pair that rarely shares a paper is nested, such as language models and large language models."""

from gaps import CASES, answer, check_answer

WORKS = [CASES / "files/002/openalex-emnlp-2023.jsonl"]
SETTINGS = (10, "0.75", "0.05")
EXPECTED = answer(WORKS, *SETTINGS)


def check(run):
    return check_answer(run, EXPECTED)
