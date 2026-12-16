"""Use case 001 of lsh-minhash-signer: the MinHash signature of its shingles.json with 4 hash functions and
seed 42."""

from signer import answer, check_answer

EXPECTED = answer("001", 4, 42)


def check(run):
    return check_answer(run, EXPECTED)
