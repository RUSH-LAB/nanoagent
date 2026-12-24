"""A case's audit.csv, computed from its references.json and api_log.jsonl by the student's rules (compare_output's
exact equality and the task's verdicts), and the check of the file a run leaves."""

import csv
import io
import json
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def audit(case):
    """The audit.csv text: call_id, verdict, matched_models (sorted, joined by ;), one row per call in log order."""
    known = json.loads((FILES / case / "references.json").read_text(encoding="utf-8"))
    models, probes = known["models"], known["probes"]
    lines = (FILES / case / "api_log.jsonl").read_text(encoding="utf-8").splitlines()
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["call_id", "verdict", "matched_models"])
    for call in (json.loads(line) for line in lines if line.strip()):
        if call["temperature"] != 0 or call["prompt_id"] not in probes:
            verdict, matched = "unverifiable", []
        else:
            references = probes[call["prompt_id"]]["reference_outputs"]
            matched = sorted(model for model in models if references[model] == call["output"])
            verdict = "unknown" if not matched else "genuine" if call["model"] in matched else "swapped"
        writer.writerow([call["call_id"], verdict, ";".join(matched)])
    return out.getvalue()


def rows(text):
    return [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(text)) if any(cell.strip() for cell in row)]


def check_file(run, expected):
    (name, text), = expected.items()
    path = Path(run) / "workspace" / name
    if not path.is_file():
        return {"correct": False, "reason": f"{name} was not saved"}
    try:
        got = rows(path.read_text(encoding="utf-8-sig"))
    except (UnicodeDecodeError, csv.Error) as error:
        return {"correct": False, "reason": f"{name} is not a readable CSV: {error}"}
    want = rows(text)
    for row, right in zip(got, want):
        if row != right:
            return {"correct": False, "reason": f"{name} has the row {','.join(row)!r}, expected {','.join(right)!r}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"{name} has {len(got) - 1} calls, expected {len(want) - 1}"}
    return {"correct": True, "reason": f"{name} holds every call's verdict"}
