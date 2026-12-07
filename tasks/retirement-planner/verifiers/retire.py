"""What every retirement-planner verifier shares: the person's facts as the prompt states them, the student's Decimal
replay (oracle.expected, copied from verifier/oracle.py), and the reply's answer lines checked."""

import json
import re
from pathlib import Path

from oracle import expected

REASONS = {"goal_reached": "goal reached", "funding_shortfall": "savings run out", "search_limit": "not by 100"}


def money(cents):
    return f"{cents // 100}.{cents % 100:02d}"


def answer(age, investments_cents, income_cents, expenses_cents, return_bps=None, wage_bps=None, inflation_bps=None):
    """The answer lines; a rate left as None is one the prompt does not state, so its default applies."""
    result = expected({"current_age": age, "investments_cents": investments_cents, "annual_income_cents": income_cents,
                       "annual_expenses_cents": expenses_cents, "investment_return_bps": return_bps,
                       "wage_growth_bps": wage_bps, "spending_inflation_bps": inflation_bps})
    retire = result["retirement_age"]
    return [f"Retire at: {'never' if retire is None else retire}", f"Reason: {REASONS[result['reason']]}",
            f"Final age: {result['projection_age']}",
            f"Investments: {money(result['projected_investments_cents'])}",
            f"Required: {money(result['required_investments_cents'])}"]


def check_answer(run, expected_lines):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected_lines):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected_lines):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected_lines):]}"}
    return {"correct": True, "reason": "every line is right"}
