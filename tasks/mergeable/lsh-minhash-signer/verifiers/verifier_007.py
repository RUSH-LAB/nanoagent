"""Use case 007 of lsh-minhash-signer: the MinHash signature of its shingles.json with 10 hash functions and
seed 99."""

from signer import answer, check_answer

EXPECTED = answer("007", 10, 99)


def check(run):
    return check_answer(run, EXPECTED)
