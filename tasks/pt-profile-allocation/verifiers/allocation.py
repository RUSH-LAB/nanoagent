"""The screen and limits as the student's rules.best takes them, its allocation as the skill's answer lines, and the
check of an answer: every limit met and the total score at the optimum (several allocations can tie)."""

import csv
import json
import re
from pathlib import Path

from rules import best

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
TOLERANCE = 1e-6
LINE = re.compile(r"(\S+): (\d+(?:\.\d+)?)%")


def read_case(case, position, sector, cash):
    """The case as rules.best takes it: limits as shares of the portfolio, the screen's rows as the universe."""
    with open(CASES / case / "screen.csv", newline="", encoding="utf-8") as handle:
        universe = [{"ticker": row["Ticker"], "sector": row["Sector"], "score": float(row["Score"])}
                    for row in csv.DictReader(handle)]
    return {"max_position": position / 100, "max_sector": sector / 100, "min_cash": cash / 100, "universe": universe}


def percent(share):
    return f"{round(share * 100, 6):g}%"


def expected_lines(case):
    weights, cash, _ = best(case)
    return [*(f"{ticker}: {percent(weight)}" for ticker, weight in weights.items()), f"Cash: {percent(cash)}"]


def verdict(case, weights, cash, shown):
    """Whether ``weights`` (ticker to percent) and ``cash`` (percent, or None for the rest) meet every limit and
    reach the optimum; ``shown`` is the answer as given, for the reason."""
    rows = {row["ticker"]: row for row in case["universe"]}
    cash = 100 - sum(weights.values()) if cash is None else cash
    unknown = [ticker for ticker in weights if ticker not in rows]
    if unknown:
        return {"correct": False, "reason": f"{unknown} are not on the screen, in {shown}"}
    if any(weight <= 0 for weight in weights.values()):
        return {"correct": False, "reason": f"a holding of 0% or less, in {shown}"}
    over = [ticker for ticker, weight in weights.items() if weight > case["max_position"] * 100 + TOLERANCE]
    if over:
        return {"correct": False, "reason": f"{over} above the {percent(case['max_position'])} position cap, in {shown}"}
    sectors = {}
    for ticker, weight in weights.items():
        sectors[rows[ticker]["sector"]] = sectors.get(rows[ticker]["sector"], 0) + weight
    crowded = [name for name, total in sectors.items() if total > case["max_sector"] * 100 + TOLERANCE]
    if crowded:
        return {"correct": False, "reason": f"{crowded} above the {percent(case['max_sector'])} sector cap, in {shown}"}
    if cash < case["min_cash"] * 100 - TOLERANCE:
        return {"correct": False, "reason": f"cash {cash:g}% is below the {percent(case['min_cash'])} floor, in {shown}"}
    if abs(sum(weights.values()) + cash - 100) > TOLERANCE:
        return {"correct": False, "reason": f"the holdings and cash add up to {sum(weights.values()) + cash:g}%, not 100%, in {shown}"}
    score = sum(weight * rows[ticker]["score"] for ticker, weight in weights.items()) / 100
    optimum = best(case)[2]
    if score < optimum - TOLERANCE:
        return {"correct": False, "reason": f"the total score is {score:.6f}, but {optimum:.6f} is possible, in {shown}"}
    return {"correct": True, "reason": f"every limit met at the best total score, {optimum:.6f}"}


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_allocation(run, case):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    weights, cash = {}, None
    for line in lines:
        found = LINE.fullmatch(line)
        if not found:
            return {"correct": False, "reason": f"answer line {line!r} is not 'TICKER: N%' or 'Cash: N%'"}
        name, value = found.group(1), float(found.group(2))
        if name in weights or (name == "Cash" and cash is not None):
            return {"correct": False, "reason": f"{name} is given twice, in {lines}"}
        if name == "Cash":
            cash = value
        else:
            weights[name] = value
    if cash is None:
        return {"correct": False, "reason": f"no 'Cash: N%' line, in {lines}"}
    return verdict(case, weights, cash, lines)
