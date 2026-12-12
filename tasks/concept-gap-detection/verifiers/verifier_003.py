"""Use case 003 of concept-gap-detection: EMNLP 2023 and 2024 in two files, at least 20 papers, cosine 0.75, Jaccard 0.02: one gap, and nine close pairs that rarely share a paper are nested, such as language models and large language models."""

from gaps import CASES, answer, check_answer

WORKS = [CASES / "files/003/openalex-emnlp-2023.jsonl", CASES / "files/003/openalex-emnlp-2024.jsonl"]
SETTINGS = (20, "0.75", "0.02")
EXPECTED = answer(WORKS, *SETTINGS)


def check(run):
    return check_answer(run, EXPECTED)
