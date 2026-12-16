"""Use case 005 of concept-gap-detection: EMNLP 2024, at least 20 papers, cosine 0.7, Jaccard 0.02: no gap, since every close pair that rarely shares a paper is nested, such as hallucinations and hallucination mitigation."""

from gaps import CASES, answer, check_answer

WORKS = [CASES / "files/005/openalex-emnlp-2024.jsonl"]
SETTINGS = (20, "0.7", "0.02")
EXPECTED = answer(WORKS, *SETTINGS)


def check(run):
    return check_answer(run, EXPECTED)
