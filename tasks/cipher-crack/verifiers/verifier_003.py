"""Use case 003 of cipher-crack: the ciphertext in the prompt and the one key that turns it into English."""

from cases import decipher
from reply import check_reply

CIPHERTEXT = "MAX VHWX BL 4719, MKR MAX ZKXXG WHHK YBKLM."
# The key under which the ciphertext reads as English: the one fact code cannot work out from the input.
KEY = "T"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
