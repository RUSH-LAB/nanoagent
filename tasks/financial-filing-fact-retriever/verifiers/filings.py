"""What every financial-filing-fact-retriever verifier shares: the case's report pages read into one fact per printed
amount (company, period, scope, metric, value, unit), the one fact matching the prompt's four parts, and the reply's
Value and Unit lines checked."""

import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
COMPANIES = {"Aster Vale Robotics, Inc.": "Aster Vale Robotics", "Blue Harbor Foods, Inc.": "Blue Harbor Foods",
             "Cinder Peak Energy SE": "Cinder Peak Energy", "Elmstead Packaging Corp.": "Elmstead Packaging",
             "Fjordline Shipping ASA": "Fjordline Shipping"}
UNITS = {"(in millions of US dollars)": "USD million", "(in thousands of US dollars)": "USD thousand",
         "(in millions of euros)": "EUR million"}
QUARTERS = {"March 31": "Q1", "June 30": "Q2"}


def amount(printed):
    """An amount as copied: no separators, a negative with a minus sign."""
    plain = printed.replace(",", "")
    return "-" + plain[1:-1] if plain.startswith("(") else plain


def period(caption, year, quarterly):
    """The period a column reports, or None for a year to date. Calendar fiscal years: FY2025 ends December 31, 2025."""
    if caption in ("Year ended December 31", "December 31"):
        return f"FY{year}"
    if caption.startswith("Three months ended "):
        return f"FY{year} {QUARTERS[caption.removeprefix('Three months ended ')]}"
    if quarterly and caption in QUARTERS:
        return f"FY{year} {QUARTERS[caption]}"
    return None


def columns(captions, years):
    """Each column's period: a caption is printed right-aligned over its columns, so a column belongs to the first
    caption ending at or after it."""
    ends = [(m.end(), m.group()) for m in re.finditer(r"\S+(?: \S+)*", captions)]
    return [(next(text for end, text in ends if end >= m.end()), m.group()) for m in re.finditer(r"\d{4}", years)]


def records(case):
    """Every amount the case's reports print, one record per line and column."""
    found = []
    for path in sorted((FILES / case).glob("*.txt")):
        lines = path.read_text(encoding="utf-8").splitlines()
        company, quarterly = COMPANIES[lines[0]], lines[1].startswith("QUARTERLY")
        i = 0
        while i < len(lines):
            if lines[i] not in UNITS:
                i += 1
                continue
            title, unit = lines[i - 1], UNITS[lines[i]]
            cols = [period(caption, year, quarterly) for caption, year in columns(lines[i + 1], lines[i + 2])]
            section, i = None, i + 3
            while i < len(lines) and lines[i]:
                label, values = lines[i][:46].strip(), lines[i][46:].split()
                if not values:
                    section = label
                elif "SEGMENT INFORMATION" in title:
                    if section == "Revenue" and label != "Total revenue":
                        found += [{"company": company, "period": p, "scope": f"Segment: {label}", "metric": "Revenue",
                                   "value": amount(v), "unit": unit} for p, v in zip(cols, values) if p]
                else:
                    found += [{"company": company, "period": p, "scope": "Consolidated", "metric": label,
                               "value": amount(v), "unit": unit} for p, v in zip(cols, values) if p]
                i += 1
    return found


def answer(case, company, period, scope, metric):
    """The answer lines for the one figure the pages print for all four parts; every page printing it agrees."""
    values = {(r["value"], r["unit"]) for r in records(case)
              if (r["company"], r["period"], r["scope"], r["metric"]) == (company, period, scope, metric)}
    assert len(values) <= 1, values
    if not values:
        return ["Value: not reported"]
    value, unit = values.pop()
    return [f"Value: {value}", f"Unit: {unit}"]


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
