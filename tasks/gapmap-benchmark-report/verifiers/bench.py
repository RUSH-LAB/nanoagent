"""What every gapmap-benchmark-report verifier shares: the case's results.csv, as the benchmark harness writes it, read
into the student's runs, the student's report (rules.report) for the case's minimum of ok runs, and the reply's
lines checked, one per corpus size."""

import csv
import json
import re
from pathlib import Path

from rules import METHODS, METRICS, report

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def runs(case):
    with (FILES / case / "results.csv").open(encoding="utf-8", newline="") as handle:
        return [{**row, **{key: int(row[key]) for key in ("corpus_size", *METRICS)}} for row in csv.DictReader(handle)]


def line(row):
    """One corpus size: each method's ok runs and lower medians (- when too few runs), the speedup and the verdict."""
    def method(name):
        summary = row[name]
        medians = " ".join("-" if summary[metric] is None else str(summary[metric]) for metric in METRICS)
        return f"{name} {summary['runs']} {medians}"
    speedup = "-" if row["speedup_pct"] is None else f"{row['speedup_pct']}%"
    return f"{row['corpus_size']} | " + " | ".join(method(name) for name in METHODS) + \
        f" | {speedup} | {'yes' if row['lsh_wins'] else 'no'}"


def answer(case, min_runs):
    return [line(row) for row in report(runs(case), min_runs)]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer has no line for corpus size {want.split()[0]}: {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected):]}"}
    return {"correct": True, "reason": f"the answer's {len(expected)} lines are right"}
