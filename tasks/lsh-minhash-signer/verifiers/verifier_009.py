"""Use case 009 of lsh-minhash-signer: the MinHash signature of its shingles.json with 24 hash functions and
seed 1863."""

from signer import answer, check_answer

EXPECTED = answer("009", 24, 1863)


def check(run):
    return check_answer(run, EXPECTED)
