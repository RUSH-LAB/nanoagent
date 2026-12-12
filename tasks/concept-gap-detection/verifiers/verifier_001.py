"""Use case 001 of concept-gap-detection: EMNLP 2024, at least 12 papers, cosine 0.75, Jaccard 0.03: model names such as GPT-4 sort before lower case."""

from gaps import CASES, answer, check_answer

WORKS = [CASES / "files/001/openalex-emnlp-2024.jsonl"]
SETTINGS = (12, "0.75", "0.03")
EXPECTED = answer(WORKS, *SETTINGS)


def check(run):
    return check_answer(run, EXPECTED)
