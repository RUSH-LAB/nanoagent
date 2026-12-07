"""Use case 002 of cipher-crack: the ciphertext in the prompt and the one key that turns it into English."""

from cases import decipher
from reply import check_reply

CIPHERTEXT = "QIIX EX XLI XVIILSYWI EJXIV WGLSSP ERH FVMRK XLI JPEWLPMKLX"
# The key under which the ciphertext reads as English: the one fact code cannot work out from the input.
KEY = "E"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
