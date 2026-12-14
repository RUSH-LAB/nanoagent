"""Use case 010 of cipher-crack: key W (+22) with lowercase ciphertext input normalized to uppercase."""

from cases import decipher
from reply import check_reply

CIPHERTEXT = "PDA XWYGQL CAJANWPKN OPWNPO WP 23:00 KJ BHKKN 3."
KEY = "W"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
