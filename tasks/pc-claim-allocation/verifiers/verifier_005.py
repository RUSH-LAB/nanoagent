"""Use case 005 of pc-claim-allocation: the per-admission cap binds.

The hospital's itemized bill, itemized-bill.pdf, was printed from these lines."""

from claims import answer, check_answer, printed

PROVIDER = "St. Brendan Regional Hospital"
TITLE = "Itemized Bill, Inpatient Admission 10/19/2026 to 10/22/2026"
PATIENT, ACCOUNT, CLAIM = "Margaret Lindqvist", "IP-4410923", "IP-70318"
LINES = [  # (date, code, description, charge, allowed)
    ("10/19/2026", "0120", "Room and board, semi-private, 3 nights", "14,850.00", "9,120.00"),
    ("10/19/2026", "0360 / 47562", "Surgery, laparoscopic cholecystectomy", "22,400.00", "13,560.40"),
    ("10/19/2026", "0370 / 00790", "Anesthesia, upper abdominal procedure", "4,100.00", "2,215.00"),
    ("10/19/2026", "0250", "Pharmacy, general", "1,870.00", "942.18"),
]

# The plan's terms as the prompt states them, in cents and basis points.
EXPECTED = answer([(CLAIM, "health", printed(LINES), 100000, 40000, 2000, 1500000)])


def check(run):
    return check_answer(run, EXPECTED)
