"""The five cases' shared solver and check (copied into tasks/pt-portfolio-metrics/verifiers/metrics.py): the student's
rules.expected over a case's values (an attached CSV of dates and values, or values the message tells), and the final
reply's answer."""

import csv
import json
import re
from pathlib import Path

from rules import expected

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
LABELS = {"cumulative_return": "Cumulative return", "annualized_volatility": "Annualized volatility",
          "sharpe_ratio": "Sharpe ratio", "max_drawdown": "Max drawdown"}
# A value right to 4 decimals is within half a unit of the 4th decimal of the exact one.
TOLERANCE = 0.5e-4 + 1e-12


def read_csv(case, name, value_column):
    with open(FILES / case / name, encoding="utf-8-sig", newline="") as file:
        return [{"date": row["Date"], "nav": float(row[value_column].replace(",", "").replace("$", ""))}
                for row in csv.DictReader(file)]


def solve(series, risk_free_annual, periods_per_year):
    """(the answer's lines, each metric's exact value or None), for the series' metrics under the student's rules."""
    key = expected({"series": series, "risk_free_annual": risk_free_annual, "periods_per_year": periods_per_year})
    if key["status"] != "ok":
        return ["invalid"], {}
    values = {field: key[field] for field in LABELS}
    return [f"{LABELS[f]}: {'n/a' if v is None else f'{v:.4f}'}" for f, v in values.items()], values


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def right(line, label, value):
    found = re.fullmatch(rf"{label}: (\S+)", line)
    if not found:
        return False
    if value is None:
        return found[1].lower() == "n/a"
    try:
        return abs(float(found[1]) - value) <= TOLERANCE
    except ValueError:
        return False


def check(run, expected_lines, values):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if not values:
        ok = [line.lower() for line in lines] == ["invalid"]
    else:
        ok = len(lines) == len(LABELS) and all(right(line, LABELS[f], values[f]) for line, f in zip(lines, LABELS))
    if not ok:
        return {"correct": False, "reason": f"the answer is {lines!r}, not {expected_lines!r}"}
    return {"correct": True, "reason": "every metric is right"}
