import csv
import json
import re
from pathlib import Path

SOURCE = (
    Path(__file__).resolve().parents[1]
    / "use-cases/files/001/apple-2024-filing-extracts.csv"
)
YEARS = ("2025", "2026", "2027")


def expected_from(path):
    amounts = {}
    in_notes = False
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.reader(f):
            if not row:
                in_notes = False
            elif row == ["Notes payable"]:
                in_notes = True
            elif in_notes and row[0] in YEARS:
                year = row[0]
                if year in amounts:
                    raise ValueError(f"Duplicate notes row for {year}")
                amounts[year] = int(row[1].replace("$", "").replace(",", "").strip())
    if set(amounts) != set(YEARS):
        raise ValueError("Missing requested year in the notes schedule")
    return [f"FY{y}: {amounts[y]}" for y in YEARS] + [f"Total: {sum(amounts.values())}"]


EXPECTED = expected_from(SOURCE)


def check(run):
    transcript = json.loads((Path(run) / "transcript.json").read_text())
    replies = [e["content"] for e in transcript["entries"] if e["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return {"correct": False, "reason": "Missing final answer block"}
    lines = [line.strip() for line in blocks[-1].splitlines() if line.strip()]
    if len(lines) != len(EXPECTED):
        return {"correct": False, "reason": "Expected three annual amounts and one total"}
    for got, want in zip(lines, EXPECTED):
        label, amount = want.split(": ")
        match = re.fullmatch(
            re.escape(label) + r"\s*:\s*\+?(\d+|\d{1,3}(?:,\d{3})+)", got
        )
        if not match or int(match[1].replace(",", "")) != int(amount):
            return {"correct": False, "reason": f"For {label}, expected {amount}; received {got!r}"}
    return {"correct": True, "reason": "All three annual amounts and the total agree"}
