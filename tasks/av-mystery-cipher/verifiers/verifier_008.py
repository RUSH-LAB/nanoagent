"""Use case 008 of av-mystery-cipher: a forum post copied into forum_post.txt, affine with a = 5 and b = 12."""

from cipher import affine_mapping
from crack import CASES, check_answer, solve

# The key the message was encoded with: what the message alone cannot give.
MAPPING = affine_mapping(5, 12)
CIPHERTEXT = (CASES / "files/008/forum_post.txt").read_text(encoding="utf-8").strip()
EXPECTED = solve(CIPHERTEXT, mapping=MAPPING)


def check(run):
    return check_answer(run, EXPECTED)
