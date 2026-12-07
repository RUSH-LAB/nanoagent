"""Use case 005 of av-mystery-cipher: a friend's text message, Atbash."""

from cipher import LOWER
from crack import check_answer, solve, told

# The key the message was encoded with: what the message alone cannot give.
MAPPING = LOWER[::-1]
CIPHERTEXT = "Nvvg nv zg gsv yrpv hsvw zugvi ofmxs zmw yirmt gsv xlnrx blf kilnrhvw."
EXPECTED = solve(told("005", CIPHERTEXT), mapping=MAPPING)


def check(run):
    return check_answer(run, EXPECTED)
