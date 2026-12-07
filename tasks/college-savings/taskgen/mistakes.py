"""Checks that no college-savings case is degenerate: each plausible mistake, written as another bills or replay,
changes at least one case's answer. Run from tasks/college-savings/verifiers."""

import importlib
import sys

sys.path.insert(0, ".")
import calculations  # noqa: E402
import plan  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RIGHT = {case: importlib.import_module(f"verifier_{case}").EXPECTED for case in CASES}
ARGS = {
    "001": dict(months=120, savings_cents=800000, cost_cents=2500000, years=4),
    "002": dict(months=66, savings_cents=1550000, cost_cents=3200000, years=4, return_bps=600, inflation_bps=500,
                budget_cents=60000),
    "003": dict(months=0, savings_cents=4000000, cost_cents=2200000, years=2, return_bps=300),
    "004": dict(months=36, savings_cents=9000000, cost_cents=2000000, years=4, budget_cents=10000),
    "005": dict(months=18, savings_cents=500000, cost_cents=950000, years=2, return_bps=450, inflation_bps=300,
                budget_cents=25000),
}
rounded = calculations.rounded
original = {"bills": calculations.bills, "replay": calculations.replay, "normalize": calculations.normalize}


def bills_rounded_up_years(a):
    """Costs inflated once per started year until enrollment (18 months counted as two years)."""
    cost, due = a["annual_college_cost_cents"], {}
    for _ in range(-(-a["months_until_enrollment"] // 12)):
        cost += rounded(cost * a["cost_inflation_bps"], 10000)
    for year in range(a["college_years"]):
        if year:
            cost += rounded(cost * a["cost_inflation_bps"], 10000)
        due[a["months_until_enrollment"] + 12 * year] = cost
    return due


def bills_not_inflated(a):
    return original["bills"](dict(a, cost_inflation_bps=0))


def replay_with(deposit_first=False, deposit_in_college=False, last_deposit=True):
    def replay(a, due, contribution, additional_now=0):
        balance = a["current_savings_cents"] + additional_now
        enrollment = balance if a["months_until_enrollment"] == 0 else None
        months = a["months_until_enrollment"]
        for month in range(max(due) + 1):
            if month:
                deposits = (month <= months if last_deposit else month < months) or deposit_in_college
                if deposit_first and deposits:
                    balance += contribution
                balance += rounded(balance * a["investment_return_bps"], 120000)
                if not deposit_first and deposits:
                    balance += contribution
            if month == months:
                enrollment = balance
            balance -= due.get(month, 0)
            if balance < 0:
                return {"funded": False, "first_shortfall_month": month, "enrollment_balance": enrollment,
                        "final_balance": None}
        return {"funded": True, "first_shortfall_month": None, "enrollment_balance": enrollment, "final_balance": balance}
    return replay


def normalize_with_defaults(return_bps, inflation_bps):
    def normalize(value):
        value = dict(value)
        value["investment_return_bps"] = return_bps if value["investment_return_bps"] is None else value["investment_return_bps"]
        value["cost_inflation_bps"] = inflation_bps if value["cost_inflation_bps"] is None else value["cost_inflation_bps"]
        return original["normalize"](value)
    return normalize


def mistake(name, **patches):
    for attr, value in patches.items():
        setattr(calculations, attr, value)
    try:
        got = {case: plan.expected(**ARGS[case]) for case in CASES}
    finally:
        for attr, value in original.items():
            setattr(calculations, attr, value)
    changed = [case for case in CASES if got[case] != RIGHT[case]]
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


assert {case: plan.expected(**ARGS[case]) for case in CASES} == RIGHT
results = [
    mistake("a started year until enrollment counted as a whole year", bills=bills_rounded_up_years),
    mistake("costs not inflated", bills=bills_not_inflated),
    mistake("deposits made before the month's growth", replay=replay_with(deposit_first=True)),
    mistake("deposits kept up during college", replay=replay_with(deposit_in_college=True)),
    mistake("no deposit in the enrollment month", replay=replay_with(last_deposit=False)),
    mistake("defaults of 6% return and 3% inflation", normalize=normalize_with_defaults(600, 300)),
    mistake("defaults of 5% return and 3% inflation", normalize=normalize_with_defaults(500, 300)),
    mistake("defaults of 7% return and 4% inflation", normalize=normalize_with_defaults(700, 400)),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
