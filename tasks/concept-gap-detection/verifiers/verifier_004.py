"""Use case 004 of concept-gap-detection: ACL 2023, at least 15 papers, cosine 0.7, Jaccard 0.02: one gap; machine translation and neural machine translation are nested."""

from gaps import CASES, answer, check_answer

WORKS = [CASES / "files/004/openalex-acl-2023.jsonl"]
SETTINGS = (15, "0.7", "0.02")
EXPECTED = answer(WORKS, *SETTINGS)


def check(run):
    return check_answer(run, EXPECTED)
