"""Use case 004 of pc-claim-allocation: the coinsurance lands on an exact half cent, which rounds up.

The clinic's statement of account, statement.pdf, was printed from these lines."""

from claims import answer, check_answer, printed

PROVIDER = "Northside Physical Therapy & Sports Rehab"
TITLE = "Statement of Account"
PATIENT, ACCOUNT, CLAIM = "Riley Okafor", "NPT-08812", "PT-20931"
LINES = [  # (date, code, description, charge, allowed)
    ("10/06/2026", "97163", "PT evaluation, high complexity", "185.00", "142.30"),
    *[(date, "97110", "Therapeutic exercise, 4 units", "140.00", "122.00")
      for date in ("10/09/2026", "10/14/2026", "10/19/2026", "10/23/2026", "10/28/2026", "11/02/2026")],
    ("11/02/2026", "L1833", "Knee orthosis, adjustable, prefabricated", "300.00", "250.00"),
]

# The plan's terms as the prompt states them, in cents and basis points.
EXPECTED = answer([(CLAIM, "health", printed(LINES), 25000, 0, 1500, 300000)])


def check(run):
    return check_answer(run, EXPECTED)
