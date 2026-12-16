"""A case's plan, told in its prompt, solved by the student's calculations.solve and written as the skill's answer lines."""

import json
import re
from pathlib import Path

from calculations import solve


def dollars(cents):
    return f"${cents // 100:,}.{cents % 100:02d}"


def lines(result):
    """The answer lines the skill states, from solve's result."""
    monthly = result["minimum_monthly_contribution_cents"]
    left = result["projected_balance_after_final_payment_cents"]
    if result["fits_monthly_budget"] is None:
        budget = "Budget: none"
    elif not result["monthly_plan_possible"]:
        budget = "Budget: does not fit"
    elif result["fits_monthly_budget"]:
        budget = "Budget: fits"
    else:
        budget = f"Budget: short by {dollars(result['monthly_budget_shortfall_cents'])}"
    return [
        f"Monthly contribution: {'not possible' if monthly is None else dollars(monthly)}",
        f"Saved at enrollment: {dollars(result['projected_savings_at_enrollment_cents'])}",
        f"Total college cost: {dollars(result['projected_total_college_cost_cents'])}",
        f"Left after final bill: {'none' if left is None else dollars(left)}",
        f"Extra needed now: {dollars(result['additional_savings_needed_now_cents'])}",
        budget,
    ]


def expected(months, savings_cents, cost_cents, years, return_bps=None, inflation_bps=None, budget_cents=None):
    return lines(solve({
        "months_until_enrollment": months, "current_savings_cents": savings_cents,
        "annual_college_cost_cents": cost_cents, "college_years": years, "investment_return_bps": return_bps,
        "cost_inflation_bps": inflation_bps, "monthly_budget_cents": budget_cents}))


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for index, want in enumerate(expected_lines):
        line = got[index] if index < len(got) else None
        if line != want:
            return {"correct": False, "reason": f"line {index + 1} is {line!r}, expected {want!r}"}
    if len(got) > len(expected_lines):
        return {"correct": False, "reason": f"extra line {got[len(expected_lines)]!r}"}
    return {"correct": True, "reason": "every line matches"}
