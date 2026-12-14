"""Use case 006 of cipher-crack: ROT13 symmetric key N with digits, hyphen, and colon."""

from cases import decipher
from reply import check_reply

CIPHERTEXT = "SYVTUG 408 QRCNEGF TNGR O-12 NG 07:45 FUNEC"
KEY = "N"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
