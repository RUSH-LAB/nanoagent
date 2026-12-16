"""Use case 009 of av-mystery-cipher: a family group chat message, a progressive shift starting at 0 and growing by 1, punctuation and digits skipped."""

from cipher import progressive_shifts
from crack import check_answer, solve, told

# The key the message was encoded with: what the message alone cannot give.
SHIFTS = progressive_shifts(0, 1)
CIPHERTEXT = (
    'Mfgwmsm tweoo: Fuigiusr 3ly wq 7.45nl, bben vtut wo Dsq Pfdme (fhn odb Qvao!). Dumsm 2 jwyspe bt ixv heui, pec'
    " 2019 zcdqxryy hvm Tty'f ytoj."
)
EXPECTED = solve(told("009", CIPHERTEXT), shifts=SHIFTS)


def check(run):
    return check_answer(run, EXPECTED)
