"""Determine the follow-up list from the original incident exports."""

import csv
import json
from collections import defaultdict
from io import StringIO
from itertools import zip_longest
from pathlib import Path

FILES = Path(__file__).resolve().parents[1] / "use-cases" / "files"
REPORT = "shipment_followup.csv"
HEADER = ["batch_id", "shipment_id", "issue", "expected_status", "published_count", "published_statuses", "cause", "trace_event_id"]
PUBLIC_STATUS = {"created": "pending", "in_transit": "moving", "delivered": "delivered"}
ISSUE_BY_EVENT = {"record_dropped": "missing", "duplicate_insert": "duplicate", "status_fallback": "wrong_status", "wrong_batch": "unexpected"}


def read_rows(folder, filename):
    with (folder / filename).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source, strict=True))


def shipment(row):
    return row["batch_id"], row["shipment_id"]


def answer(case):
    folder = FILES / case
    manifest = json.loads((folder / "carrier_handoff.json").read_text(encoding="utf-8"))
    batches = {batch["batch_id"] for batch in manifest}
    expected = {
        (batch["batch_id"], row["shipment_id"]): PUBLIC_STATUS[row["carrier_status"]]
        for batch in manifest
        for row in batch["shipments"]
    }
    published = defaultdict(list)
    for row in read_rows(folder, "customer_tracking_export.csv"):
        if row["batch_id"] in batches:
            published[shipment(row)].append(row["tracking_status"])

    evidence = {}
    for line in (folder / "adapter_events.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        event = json.loads(line)
        issue = ISSUE_BY_EVENT.get(event["event"])
        if issue is None or not event.get("shipment_id") or not event.get("reason_code"):
            continue
        key = (*shipment(event), issue)
        current = evidence.get(key)
        rank = event["timestamp_utc"], event["event_id"]
        if current is None or rank > (current["timestamp_utc"], current["event_id"]):
            evidence[key] = event

    rows = []
    for key in sorted(expected.keys() | published.keys()):
        statuses = published.get(key, [])
        wanted = expected.get(key)
        issues = []
        if wanted is None:
            issues.append("unexpected")
        elif not statuses:
            issues.append("missing")
        else:
            if len(statuses) > 1:
                issues.append("duplicate")
            if any(status != wanted for status in statuses):
                issues.append("wrong_status")
        for issue in sorted(issues):
            event = evidence.get((*key, issue))
            cause, event_id = (event["reason_code"], event["event_id"]) if event else ("unproven", "")
            rows.append([*key, issue, wanted or "", len(statuses), "|".join(sorted(set(statuses))), cause, event_id])

    output = StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(rows)
    return {REPORT: output.getvalue()}


def check_answer(run, expected):
    try:
        report = Path(run) / "workspace" / REPORT
        if not report.is_file() or report.is_symlink():
            return {"correct": False, "reason": f"Missing regular file {REPORT}"}
        with report.open(encoding="utf-8-sig", newline="") as source:
            actual = [[value.strip() for value in row] for row in csv.reader(source, strict=True) if row]
    except (OSError, UnicodeError, csv.Error) as error:
        return {"correct": False, "reason": f"Cannot read {REPORT}: {error}"}
    wanted = csv.reader(StringIO(expected[REPORT]), strict=True)
    for number, (want, got) in enumerate(zip_longest(wanted, actual), 1):
        if want != got:
            shown = ",".join(got) if got is not None else "(missing)"
            expected_row = ",".join(want) if want is not None else "(no row)"
            return {"correct": False, "reason": f"{REPORT} row {number}: got {shown}, expected {expected_row}"}
    return {"correct": True, "reason": "All customer-visible discrepancies and supporting events match"}
