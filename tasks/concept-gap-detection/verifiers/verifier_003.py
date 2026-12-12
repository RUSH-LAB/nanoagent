"""Use case 003 of concept-gap-detection: ACL 2023 and 2024 in two files, at least 10 papers, cosine 0.77, Jaccard 0.05: prefix tuning and prompt tuning, and sentence and word embeddings, have a Jaccard of exactly 0.05 and one keyword of each on exactly 10 papers."""

from gaps import CASES, answer, check_answer

WORKS = [CASES / "files/003/openalex-acl-2023.jsonl", CASES / "files/003/openalex-acl-2024.jsonl"]
SETTINGS = (10, "0.77", "0.05")
EXPECTED = answer(WORKS, *SETTINGS)


def check(run):
    return check_answer(run, EXPECTED)
