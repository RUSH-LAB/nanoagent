"""Use case 002 of av-mystery-cipher: a mystery geocache's text, Vigenère with the keyword cedar."""

from cipher import vigenere_shifts
from crack import check_answer, solve, told

# The key the message was encoded with: what the message alone cannot give.
SHIFTS = vigenere_shifts("cedar")
CIPHERTEXT = (
    "Yiol uqrh! Tyg gdcyg mv ak P 29 43.170 A 095 23.512, lnjkhh a yqpoon nsj bvjmqd kji whzth eeeel irfo xke xcxh."
    " Bikrj yfwv rwe riq, tyg prg jjiht zu xlnp."
)
EXPECTED = solve(told("002", CIPHERTEXT), shifts=SHIFTS)


def check(run):
    return check_answer(run, EXPECTED)
