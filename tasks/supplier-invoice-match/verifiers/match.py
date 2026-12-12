"""Compute the AP review from the close's original exports."""

import csv
from collections import Counter
from io import StringIO
from itertools import zip_longest
from pathlib import Path

FILES = Path(__file__).resolve().parents[1] / "use-cases" / "files"
REPORT = "invoice_review.csv"
HEADER = ["invoice_id", "invoice_line", "decision", "reason_codes", "available_qty", "authorized_unit_cents"]


def read_rows(folder, filename):
    with (folder / filename).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source, strict=True))


def po_line(row):
    return row["po_id"], row["po_line"]


def answer(case):
    folder = FILES / case
    purchase_orders = {po_line(row): row for row in read_rows(folder, "purchase_orders.csv")}
    received = Counter()
    for row in read_rows(folder, "receiving.csv"):
        if row["status"] == "posted":
            sign = 1 if row["movement"] == "receipt" else -1
            received[po_line(row)] += sign * int(row["quantity"])
    approved = Counter()
    for row in read_rows(folder, "ap_approvals.csv"):
        if row["status"] == "approved":
            approved[po_line(row)] += int(row["quantity"])

    output = StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(HEADER)
    for line in read_rows(folder, "pending_invoice_lines.csv"):
        key = po_line(line)
        po = purchase_orders.get(key)
        reasons = []
        available = price = ""
        if po is None:
            reasons.append("unknown_po_line")
        elif po["supplier_id"] != line["supplier_id"]:
            reasons.append("supplier_mismatch")
        else:
            available = max(0, min(int(po["ordered_qty"]), received[key]) - approved[key])
            price = int(po["unit_price_cents"])
            quantity = int(line["quantity"])
            if quantity <= 0:
                reasons.append("invalid_quantity")
            if quantity > available:
                reasons.append("quantity_over_available")
            if int(line["unit_price_cents"]) != price:
                reasons.append("price_mismatch")
        writer.writerow([line["invoice_id"], line["invoice_line"], "hold" if reasons else "approve", "|".join(sorted(reasons)), available, price])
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
    return {"correct": True, "reason": "All invoice-line decisions match the original exports"}
