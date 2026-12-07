"""Use case 004 of av-mystery-cipher: a notebook page typed up as notebook_page.txt, a progressive shift starting at 3 and growing by 2."""

from cipher import progressive_shifts
from crack import CASES, check_answer, solve

# The key the message was encoded with: what the message alone cannot give.
SHIFTS = progressive_shifts(3, 2)
CIPHERTEXT = (CASES / "files/004/notebook_page.txt").read_text(encoding="utf-8").strip()
EXPECTED = solve(CIPHERTEXT, shifts=SHIFTS)


def check(run):
    return check_answer(run, EXPECTED)
