"""Use case 008 of cipher-crack: key R (+17) testing enciphering vs deciphering direction and apostrophes."""

from cases import decipher
from reply import check_reply

CIPHERTEXT = "UFE'K FGVE SFO 7 LEKZC WIZURP'J RLUZK ZJ UFEV!"
KEY = "R"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
