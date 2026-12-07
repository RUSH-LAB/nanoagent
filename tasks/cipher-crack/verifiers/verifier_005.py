"""Use case 005 of cipher-crack: the ciphertext in the prompt and the one key that turns it into English."""

from cases import decipher
from reply import check_reply

CIPHERTEXT = "AQHMF SVN DWSQZ QNODR ZMC SGD NKC LZO"
# The key under which the ciphertext reads as English: the one fact code cannot work out from the input.
KEY = "Z"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
