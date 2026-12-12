"""Use case 005 of concept-gap-detection: ACL 2024, at least 10 papers, cosine 0.7, never on the same paper (Jaccard 0): large and multilingual language models share 3 papers."""

from gaps import CASES, answer, check_answer

WORKS = [CASES / "files/005/openalex-acl-2024.jsonl"]
SETTINGS = (10, "0.7", "0")
EXPECTED = answer(WORKS, *SETTINGS)


def check(run):
    return check_answer(run, EXPECTED)
