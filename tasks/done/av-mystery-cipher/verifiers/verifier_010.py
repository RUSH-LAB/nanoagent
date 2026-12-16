"""Use case 010 of av-mystery-cipher: a sister's letter copied into letter.txt, a random letter substitution."""

from crack import CASES, check_answer, solve

# The key the message was encoded with: what the message alone cannot give.
MAPPING = "sbnpzagowifuqhrydlvjkecxtm"
CIPHERTEXT = (CASES / "files/010/letter.txt").read_text(encoding="utf-8").strip()
EXPECTED = solve(CIPHERTEXT, mapping=MAPPING)


def check(run):
    return check_answer(run, EXPECTED)
