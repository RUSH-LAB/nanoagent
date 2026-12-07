"""What every wash-sale-lot-auditor verifier checks: the final reply's last <answer> block gives, for each sale in the
attached trade history, its realized gain after wash-sale adjustments and its disallowed loss, then the total, as
SKILL.md states. The rule is the student's (submissions/wash-sale-lot-auditor/verifier/rules.py, replay_shares):
shares sold first in, first out; each loss share's loss is disallowed when an unsold share of the same stock bought
within 30 days before or after the sale (inclusive) has not yet absorbed a loss, the earliest such share taking it
and its basis rising by the loss."""

import csv
import json
import re
from datetime import date
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
WINDOW = 30


def trades(case):
    """Each trade: (day number, date as written, side, symbol, shares, price in cents), in date order."""
    rows = []
    with open(FILES / case / "trade_history.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            month, day, year = map(int, row["Trade Date"].split("/"))
            rows.append((date(year, month, day).toordinal(), row["Trade Date"], row["Action"], row["Symbol"],
                         int(row["Quantity"]), round(float(row["Price"]) * 100)))
    return sorted(rows)


def audit(case):
    """The student's replay_shares: [(date, symbol, realized cents, disallowed cents)] per sale, in date order."""
    rows = trades(case)
    shares = [{"symbol": symbol, "day": day, "basis": price, "sold": False, "absorbed": False}
              for day, _, side, symbol, count, price in rows if side == "Bought" for _ in range(count)]
    found = []
    for day, written, side, symbol, count, price in rows:
        if side != "Sold":
            continue
        held = [s for s in shares if s["symbol"] == symbol and s["day"] < day and not s["sold"]]
        sold = held[:count]
        assert len(sold) == count, (case, written)
        for share in sold:
            share["sold"] = True
        realized = disallowed = 0
        for share in sold:
            gain = price - share["basis"]
            twin = next((s for s in shares if s["symbol"] == symbol and abs(s["day"] - day) <= WINDOW
                         and not s["sold"] and not s["absorbed"]), None) if gain < 0 else None
            if twin is None:
                realized += gain
            else:
                twin["basis"] -= gain
                twin["absorbed"] = True
                disallowed -= gain
        found.append((written, symbol, realized, disallowed))
    return found


def money(cents):
    return f"{'-' if cents < 0 else ''}{abs(cents) // 100}.{abs(cents) % 100:02d}"


def answer(case):
    """EXPECTED: "<date> <symbol> <realized> <disallowed>" per sale in date order, then "Total: <realized>"."""
    sales = audit(case)
    return [f"{d} {s} {money(r)} {money(x)}" for d, s, r, x in sales] + [f"Total: {money(sum(r for _, _, r, _ in sales))}"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, expected):
    """Whether the answer's lines are exactly each sale's figures and the total, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.replace("$", "").replace(",", "").split()) for line in lines]
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}: {got!r}"}
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    return {"correct": True, "reason": f"the answer is exactly {expected!r}"}
