"""Use case 001 of pc-claim-allocation: the patient owes nothing of the billed-minus-allowed difference.

The hospital's itemized statement, statement.pdf, was printed from these lines."""

from claims import answer, check_answer, printed

PROVIDER = "Mercy Ridge Medical Center"
TITLE = "Itemized Statement, Emergency Department"
PATIENT, ACCOUNT, CLAIM = "Jordan Avery", "ER-2611-30457", "88-4471"
LINES = [  # (date, code, description, charge, allowed)
    ("11/08/2026", "0450 / 99284", "Emergency room facility, level 4", "2,480.00", "1,312.40"),
    ("11/08/2026", "99284", "Emergency physician services", "890.00", "402.15"),
    ("11/08/2026", "70450", "CT head or brain without contrast", "1,650.00", "611.80"),
    ("11/08/2026", "80053", "Comprehensive metabolic panel", "340.00", "96.25"),
]

# The plan's terms as the prompt states them, in cents and basis points.
EXPECTED = answer([(CLAIM, "health", printed(LINES), 150000, 115000, 2000, 500000)])


def check(run):
    return check_answer(run, EXPECTED)
