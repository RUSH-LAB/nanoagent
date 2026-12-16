"""Use case 008 of lsh-minhash-signer: the MinHash signature of its shingles.json with 1 hash function and
seed 31337."""

from signer import answer, check_answer

EXPECTED = answer("008", 1, 31337)


def check(run):
    return check_answer(run, EXPECTED)
