"""Use case 004 of cipher-crack: the ciphertext in the prompt and the one key that turns it into English."""

from cases import decipher
from reply import check_reply

CIPHERTEXT = "WKH SDUWB LV PRYHG WR VDWXUGDB DW QRRQ"
# The key under which the ciphertext reads as English: the one fact code cannot work out from the input.
KEY = "D"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
