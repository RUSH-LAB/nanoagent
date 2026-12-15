"""Decide which fills in a dispensing log were too soon under the clinic's days-supply rule."""

import csv
import io
import json
import re
from datetime import date, timedelta
from pathlib import Path

# This clinic's schedule II generic names. A fill is schedule II when one of these is a whole word of the drug.
SCHEDULE_II = frozenset(
    {
        "amphetamine",
        "dextroamphetamine",
        "fentanyl",
        "hydrocodone",
        "hydromorphone",
        "lisdexamfetamine",
        "methadone",
        "methylphenidate",
        "morphine",
        "oxycodone",
        "oxymorphone",
    }
)
COLUMNS = ("Patient", "Drug", "Filled", "Days Supply")


def norm_name(text):
    return text.strip().casefold()


def schedule_ii(drug):
    return any(word in SCHEDULE_II for word in re.findall(r"[a-z]+", drug.casefold()))


def parse_date(text):
    match = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", text.strip())
    if not match:
        return None
    month, day, year = (int(part) for part in match.groups())
    try:
        return date(year, month, day)
    except ValueError:
        return None


def parse_days(text):
    text = text.strip()
    if re.fullmatch(r"\d+", text) and int(text) >= 1:
        return int(text)
    return None


def window(days, is_ii):
    return days // 10 if is_ii else days // 4


def audit(text):
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        return ["none"]
    if any(name not in reader.fieldnames for name in COLUMNS):
        return ["unusable"]
    parsed = []
    for index, row in enumerate(reader, start=1):
        filled = parse_date(row["Filled"] or "")
        days = parse_days(row["Days Supply"] or "")
        item = {
            "index": index,
            "patient": norm_name(row["Patient"] or ""),
            "drug": norm_name(row["Drug"] or ""),
            "drug_raw": row["Drug"] or "",
            "filled": filled,
            "days": days,
            "status": "unusable",
        }
        parsed.append(item)
    groups = {}
    for item in parsed:
        if item["filled"] is None or item["days"] is None:
            continue
        groups.setdefault((item["patient"], item["drug"]), []).append(item)
    for chain in groups.values():
        chain.sort(key=lambda item: (item["filled"], item["index"]))
        due = None
        previous = None
        for item in chain:
            if previous is None:
                item["status"] = "first"
                due = item["filled"] + timedelta(days=item["days"])
            else:
                eligible = due - timedelta(days=window(previous["days"], schedule_ii(previous["drug_raw"])))
                if item["filled"] < eligible:
                    item["status"] = "too soon"
                else:
                    item["status"] = "ok"
                    due = max(due, item["filled"]) + timedelta(days=item["days"])
            previous = item
    if not parsed:
        return ["none"]
    return [f"{item['index']} {item['status']}" for item in parsed]


def answer(case):
    root = Path(__file__).resolve().parent.parent
    text = (root / "use-cases" / "files" / case / "dispensing.csv").read_text(encoding="utf-8")
    return audit(text)


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    if got != expected:
        return {"correct": False, "reason": f"the answer is {got}, not {expected}"}
    return {"correct": True, "reason": f"the answer is {expected[0]}"}
