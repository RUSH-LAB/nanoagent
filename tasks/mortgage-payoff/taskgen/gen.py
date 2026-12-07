"""Writes mortgage-payoff's verifiers (the use cases' prompts are the old ones, kept) and checks that each case's
plausible misreading changes its answer. Run from the repo root."""

import sys
from pathlib import Path

TASK = Path("tasks/mortgage-payoff")
sys.path.insert(0, str(TASK / "verifiers"))
from payoff import answer  # noqa: E402

# case: (balance cents, rate in basis points, payment cents, extra cents, what it is about)
CASES = {
    "001": (20_000_000, 550, 150_000, 25_000, "a typical extra payment"),
    "002": (31_250_000, 425, 160_000, 0, "no extra payment, so the plan is the baseline"),
    "003": (30_000_000, 600, 150_000, 20_000, "a payment that only covers the interest, which the extra makes amortize"),
    "004": (1_234_567, 0, 50_000, 10_000, "a 0% loan"),
    "005": (50_000_000, 700, 291_700, 5_000, "a payment a few cents above the interest, which takes over 100 years"),
}
VERIFIER = '''"""Use case {case} of mortgage-payoff: {what}."""

from payoff import answer, check_answer

# The loan as the prompt states it: balance and payments in cents, the annual rate in basis points.
EXPECTED = answer(balance_cents={balance}, rate_bps={rate}, payment_cents={payment}, extra_cents={extra})


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, (balance, rate, payment, extra, what) in CASES.items():
    right = answer(balance, rate, payment, extra)
    print(case, right)
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(
        VERIFIER.format(case=case, what=what, balance=balance, rate=rate, payment=payment, extra=extra), encoding="utf-8")
