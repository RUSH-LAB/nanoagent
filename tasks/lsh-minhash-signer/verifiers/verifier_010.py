"""Use case 010 of lsh-minhash-signer: the MinHash signature of its shingles.json with 12 hash functions and
seed 8."""

from signer import answer, check_answer

EXPECTED = answer("010", 12, 8)


def check(run):
    return check_answer(run, EXPECTED)
