"""Use case 004 of lsh-minhash-signer: the MinHash signature of its shingles.json with 5 hash functions and
seed 0."""

from signer import answer, check_answer

EXPECTED = answer("004", 5, 0)


def check(run):
    return check_answer(run, EXPECTED)
