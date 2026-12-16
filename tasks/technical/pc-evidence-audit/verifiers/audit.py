"""The student's evidence audit (src/plugin/core.py: parse_line and audit_evidence's rules, on plain values), a case's
pages and extracted facts read from its files, and the check of the audit.csv the agent leaves."""

import csv
import io
import json
import re
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def parse_line(line):
    key, delimiter, field_value = line.partition("=")
    if delimiter and re.fullmatch(r"[a-z][a-z0-9_]{0,63}", key):
        return key, field_value
    return None


def status(pages, fact):
    """The outcome of one fact: pages maps (document, page) to the page's text."""
    if not any(document == fact["document"] for document, _ in pages):
        return "missing_document"
    text = pages.get((fact["document"], fact["page"]))
    if text is None:
        return "missing_page"
    lines = text.splitlines()
    parsed = [parse_line(line) for line in lines]
    values = sorted({pair[1] for pair in parsed if pair is not None and pair[0] == fact["field"]})
    quote_pair = parse_line(fact["evidence"])
    if fact["evidence"] == "":
        return "missing_quote"
    if fact["evidence"] not in lines:
        return "quote_mismatch"
    if quote_pair is None:
        return "malformed_quote"
    if quote_pair[0] != fact["field"]:
        return "key_mismatch"
    if quote_pair[1] != fact["value"]:
        return "value_mismatch"
    if len(values) > 1:
        return "source_conflict"
    return "supported"


def read_case(case):
    folder = CASES / case
    pages = {}
    for path in sorted((folder / "pages").glob("*/page-*.txt")):
        pages[(path.parent.name, int(path.stem.split("-")[1]))] = path.read_bytes().decode("utf-8")
    facts = [json.loads(line) for line in (folder / "extracted.jsonl").read_text(encoding="utf-8").splitlines() if line]
    return pages, facts


def expected(case):
    """{"audit.csv": its text}: a fact_id,outcome header, then each fact's outcome in the file's order."""
    pages, facts = read_case(case)
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["fact_id", "outcome"])
    writer.writerows([fact["id"], status(pages, fact)] for fact in facts)
    return {"audit.csv": out.getvalue()}


def check_file(run, expected_files):
    """audit.csv must give every fact its outcome, in the facts' order."""
    path = Path(run) / "workspace/audit.csv"
    if not path.is_file():
        return {"correct": False, "reason": "audit.csv is missing from the working folder"}
    got = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    want = expected_files["audit.csv"].splitlines()
    for index, (line, right) in enumerate(zip(got, want)):
        if [cell.strip() for cell in next(csv.reader([line]))] != next(csv.reader([right])):
            return {"correct": False, "reason": f"line {index + 1} is {line!r}, expected {right!r}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"audit.csv has {len(got)} lines, expected {len(want)}"}
    return {"correct": True, "reason": "every fact's outcome matches"}
