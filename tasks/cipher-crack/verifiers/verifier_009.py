"""Use case 009 of cipher-crack: key G (+6) with parentheses, comma, digit, and period."""

from cases import decipher
from reply import check_reply

CIPHERTEXT = "RKGBK ZNK RKJMKX GZ VOKX 9 (TUXZN YNKJ), CGOZ LUX ZCU RGTZKXTY."
KEY = "G"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
