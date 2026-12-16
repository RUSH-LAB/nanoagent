"""Use case 003 of av-mystery-cipher: a puzzle hunt clue, the affine cipher 7x + 3."""

from cipher import affine_mapping
from crack import check_answer, solve, told

# The key the message was encoded with: what the message alone cannot give.
MAPPING = affine_mapping(7, 3)
CIPHERTEXT = (
    "Gdvf gaf mhszg cfggfs xm fufsp dqzbfs hq gaf zfrxqy sxnqy, sfdy gafj hq rcxrvbhzf xsyfs zgdsghqt msxj gaf xbc,"
    " dqy pxn bhcc mhqy gaf qdjf xm gaf efszxq bax zgxcf gaf gsxeap."
)
EXPECTED = solve(told("003", CIPHERTEXT), mapping=MAPPING)


def check(run):
    return check_answer(run, EXPECTED)
