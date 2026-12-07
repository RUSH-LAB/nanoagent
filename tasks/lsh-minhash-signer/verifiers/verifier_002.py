"""Use case 002 of lsh-minhash-signer: the MinHash signature of its shingles.json with 6 hash functions and
seed 2024."""

from signer import answer, check_answer

EXPECTED = answer("002", 6, 2024)


def check(run):
    return check_answer(run, EXPECTED)
