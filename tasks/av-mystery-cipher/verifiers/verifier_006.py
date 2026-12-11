"""Use case 006 of av-mystery-cipher: an old postcard typed up as postcard.txt, Caesar with shift 11."""

from cipher import LOWER
from crack import CASES, check_answer, solve

# The key the message was encoded with: what the message alone cannot give.
MAPPING = "".join(LOWER[(n + 11) % 26] for n in range(26))
CIPHERTEXT = (CASES / "files/006/postcard.txt").read_text(encoding="utf-8").strip()
EXPECTED = solve(CIPHERTEXT, mapping=MAPPING)


def check(run):
    return check_answer(run, EXPECTED)
