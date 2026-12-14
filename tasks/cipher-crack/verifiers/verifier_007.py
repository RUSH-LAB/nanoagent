"""Use case 007 of cipher-crack: identity shift key A (0 places)."""

from cases import decipher
from reply import check_reply

CIPHERTEXT = "CHECK LOCKER 19, SPARE KEY IS INSIDE"
KEY = "A"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
