"""What every financial-filing-fact-retriever verifier shares: the case's report pages read into the student's records
(company, period, scope, metric, value, unit), the student's exact four-part match (verifier/fixtures.py's
matching_record) for the fact the prompt asks for, and the reply's Value and Unit lines checked."""

import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
COMPANIES = {"Aster Vale Robotics, Inc.": "Aster Vale Robotics", "Blue Harbor Foods, Inc.": "Blue Harbor Foods",
             "Cinder Peak Energy SE": "Cinder Peak Energy", "Elmstead Packaging Corp.": "Elmstead Packaging",
             "Fjordline Shipping ASA": "Fjordline Shipping"}
UNITS = {"(in millions of US dollars)": "USD million", "(in thousands of US dollars)": "USD thousand",
         "(in millions of euros)": "EUR million"}


def amount(printed):
    """A statement's amount as the student's record keeps it: no separators, a negative with a minus sign."""
    plain = printed.replace(",", "")
    return "-" + plain[1:-1] if plain.startswith("(") else plain


def records(case):
    """Every fact the case's reports print, one record per statement line."""
    found = []
    for path in sorted((FILES / case).glob("*.txt")):
        lines = path.read_text(encoding="utf-8").splitlines()
        company = COMPANIES[lines[0]]
        unit = column = None
        for line in lines[1:]:
            if line in UNITS:
                unit = UNITS[line]
            elif unit and not column:
                column = line.strip()
            elif unit and line.strip():
                label, value = re.fullmatch(r"(.+?)\s{2,}(\S+)", line).groups()
                segment = label.removesuffix(" segment revenue")
                found.append({"company": company, "period": column.removeprefix("End of "),
                              "scope": "Consolidated" if segment == label else f"Segment: {segment}",
                              "metric": "Revenue" if segment != label else label, "value": amount(value), "unit": unit})
            else:
                unit = column = None
    return found


def matching_record(records, company, period, scope, metric):
    """The student's matching_record, over the case's records."""
    for record in records:
        if (
            record["company"] == company
            and record["period"] == period
            and record["scope"] == scope
            and record["metric"] == metric
        ):
            return record
    return None


def answer(case, company, period, scope, metric):
    record = matching_record(records(case), company, period, scope, metric)
    return ["Value: not reported"] if record is None else [f"Value: {record['value']}", f"Unit: {record['unit']}"]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    if got != expected:
        return {"correct": False, "reason": f"the answer is {got}, not {expected}"}
    return {"correct": True, "reason": "the answer is " + "; ".join(expected)}
