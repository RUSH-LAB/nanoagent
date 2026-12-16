"""Use case 003 of lsh-minhash-signer: the MinHash signature of its shingles.json with 3 hash functions and
seed 7."""

from signer import answer, check_answer

EXPECTED = answer("003", 3, 7)


def check(run):
    return check_answer(run, EXPECTED)
