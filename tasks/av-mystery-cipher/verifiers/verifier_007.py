"""Use case 007 of av-mystery-cipher: an escape room clue card, Vigenère with the keyword orchard."""

from cipher import vigenere_shifts
from crack import check_answer, solve, told

# The key the message was encoded with: what the message alone cannot give.
SHIFTS = vigenere_shifts("orchard")
CIPHERTEXT = (
    'Kvns dfqs, rilnkv. Hyg jodewecaifq tft ahv usu nvcbeco kz tyh mvcy tyh cieoaig kru wlrqhvf, dhzfv pqb wzoz '
    'wkud tdfmgk asrjv voe thzccy dfrf. Ywyrp, bcl jhvv wse opnlwsj nlfk.'
)
EXPECTED = solve(told("007", CIPHERTEXT), shifts=SHIFTS)


def check(run):
    return check_answer(run, EXPECTED)
