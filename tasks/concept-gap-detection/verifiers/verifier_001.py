"""Use case 001 of concept-gap-detection: ACL 2024, at least 12 papers, cosine 0.65, Jaccard 0.02: four gaps, with keywords on exactly 12 papers, and LLM agents sorting before lower case."""

from gaps import CASES, answer, check_answer

WORKS = [CASES / "files/001/openalex-acl-2024.jsonl"]
SETTINGS = (12, "0.65", "0.02")
EXPECTED = answer(WORKS, *SETTINGS)


def check(run):
    return check_answer(run, EXPECTED)
