"""Writes retirement-planner's five cases (use cases and verifiers) and prints each answer next to what a plausible
misreading gives. Run from the repo root."""

import json
import sys
from pathlib import Path

TASK = Path("tasks/retirement-planner")
sys.path.insert(0, str(TASK / "verifiers"))
from retire import answer  # noqa: E402

# case: (age, investments, take-home income, expenses in cents, return, wage growth, inflation bps or None, what, prompt)
CASES = {
    "001": (50, 220_000_000, 20_000_000, 10_000_000, None, None, None, "no rates given, so the defaults apply",
            "I'm 50, I have $2.2M invested, I take home $200k a year and spend about $100k. When can I retire under "
            "the 4% rule?"),
    "002": (34, 18_500_000, 13_200_000, 8_400_000, 600, 300, 300, "every rate given",
            "My wife and I are both 34. We have $185,000 invested, bring home $132,000 a year after tax and spend "
            "around $84,000. Assume 6% returns, 3% raises and 3% inflation. At what age could we retire with the 4% "
            "rule?"),
    "003": (61, 152_000_000, 7_800_000, 5_950_000, 500, 0, 250, "already enough: retire now",
            "I'm 61 and have about $1.52M saved. I still take home $78k but my spending is $59,500 a year. If returns "
            "are 5%, no more raises, and 2.5% inflation, how much longer do I need to work?"),
    "004": (45, 2_400_000, 4_100_000, 5_200_000, 400, 100, 300, "spending beats income: the savings run out",
            "Honest question, I'm 45 with $24,000 in my 401k. I take home $41k and spend $52k a year (I know). With "
            "4% returns, 1% raises and 3% inflation, when can I retire?"),
    "005": (30, 4_000_000, 6_000_000, 5_700_000, 200, 300, 300, "saving too little for returns to catch up: never by 100",
            "I'm 30, $40k invested, take home $60k and spend $57k. I keep my money in a stable value fund that earns "
            "about 2%. Expect 3% raises and 3% inflation. When could I retire on the 4% rule?"),
}
VERIFIER = '''"""Use case {case} of retirement-planner: {what}."""

from retire import answer, check_answer

# The facts as the prompt states them, money in cents and rates in basis points (None: not stated, default applies).
EXPECTED = answer(age={age}, investments_cents={inv}, income_cents={inc}, expenses_cents={exp}, return_bps={ret},
                  wage_bps={wage}, inflation_bps={infl})


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, (age, inv, inc, exp, ret, wage, infl, what, prompt) in CASES.items():
    (TASK / "use-cases" / f"{case}.json").write_text(
        json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(
        case=case, what=what, age=age, inv=inv, inc=inc, exp=exp, ret=ret, wage=wage, infl=infl), encoding="utf-8")
    print(case, answer(age, inv, inc, exp, ret, wage, infl))
    print("    7% return:", answer(age, inv, inc, exp, 700 if ret is None else ret, wage, infl)[:1],
          "| no growth:", answer(age, inv, inc, exp, ret, 0, 0)[:1])
