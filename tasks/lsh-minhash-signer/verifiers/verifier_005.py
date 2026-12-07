"""Use case 005 of lsh-minhash-signer: the MinHash signature of its shingles.json with 8 hash functions and
seed 13."""

from signer import answer, check_answer

EXPECTED = answer("005", 8, 13)


def check(run):
    return check_answer(run, EXPECTED)
