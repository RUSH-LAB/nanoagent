"""Use case 004 of concept-gap-detection: ACL 2023, at least 12 papers, cosine 0.65, Jaccard 0.05: four gaps, among them domain adaptation and domain generalization."""

from gaps import CASES, answer, check_answer

WORKS = [CASES / "files/004/openalex-acl-2023.jsonl"]
SETTINGS = (12, "0.65", "0.05")
EXPECTED = answer(WORKS, *SETTINGS)


def check(run):
    return check_answer(run, EXPECTED)
