"""What every flight-watch-alerts verifier shares: a case's price-tracker export (one row per price check) put into
the student's alerts.HISTORY, the alerts its alert_schedule finds for the target, written in SKILL.md's form, and
the check of the final reply's last <answer> block."""

import csv
import json
import re
from pathlib import Path

import alerts
from contract import AlertsInput

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
NONE = "No alerts"


def history(case, name):
    """The checks of use-cases/files/<case>/<name>, oldest first, as the student's fare history holds them."""
    with open(FILES / case / name, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    checks = [{"at": row["Checked at"].replace(" ", "T"), "price": int(row["Lowest fare (USD)"])} for row in rows]
    if [c["at"] for c in checks] != sorted(c["at"] for c in checks):
        raise ValueError(f"{name}: the checks are not oldest first")
    return checks


def alert_times(case, name, target):
    """The answer's lines: the time of every check that sends an alert, as the export writes it, or NONE."""
    alerts.HISTORY[case] = {"checks": history(case, name)}
    found = alerts.alert_schedule(AlertsInput(watch_id=case, target_price=target), None).alerts
    return [check.at.replace("T", " ") for check in found] or [NONE]


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_alerts(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != expected:
        return {"correct": False, "reason": f"the answer is {lines}, not {expected}"}
    return {"correct": True, "reason": "the alerts are right"}
