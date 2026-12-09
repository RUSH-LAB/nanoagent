"""Use case 006 of lsh-minhash-signer: the MinHash signature of its shingles.json with 16 hash functions and
seed 1729."""

from signer import answer, check_answer

EXPECTED = answer("006", 16, 1729)


def check(run):
    return check_answer(run, EXPECTED)
