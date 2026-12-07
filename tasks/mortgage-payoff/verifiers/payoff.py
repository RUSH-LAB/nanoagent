"""What every mortgage-payoff verifier shares: the loan the prompt states, the student's Decimal replay of both
schedules (oracle.expected), and the reply's six lines checked."""

import json
import re
from pathlib import Path

from oracle import expected


def money(cents):
    return f"${cents // 100:,}.{cents % 100:02d}"


def answer(balance_cents, rate_bps, payment_cents, extra_cents):
    result = expected({"balance_cents": balance_cents, "annual_interest_bps": rate_bps,
                       "monthly_payment_cents": payment_cents, "extra_monthly_payment_cents": extra_cents})
    lines = []
    for name, schedule in (("Plan", result["plan"]), ("Baseline", result["baseline"])):
        paid = schedule["paid_off"]
        lines += [f"{name} months: {schedule['payoff_months'] if paid else 'never'}",
                  f"{name} interest: {money(schedule['total_interest_cents']) if paid else 'never'}"]
    saved = result["interest_saved_cents"]
    lines += [f"Months saved: {'n/a' if result['months_saved'] is None else result['months_saved']}",
              f"Interest saved: {'n/a' if saved is None else money(saved)}"]
    return lines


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
    return {"correct": True, "reason": "the six lines are right"}
