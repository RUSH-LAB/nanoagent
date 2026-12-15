import csv
import io
import re
from decimal import Decimal
from itertools import zip_longest
from pathlib import Path

CASE_FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
CATALOG = "Catalog shelf list.csv"
REPORT = "Shelf audit.csv"
HEADER = ("Finding", "Barcode", "Title", "Scan File", "Scan Row", "Previous Barcode")
CALL_NUMBER = re.compile(r"(\d+(?:\.\d+)?) ([A-Za-z]{3}) (\d{4})(?: v\. (\d+))?(?: c\. (\d+))?")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        yield from csv.reader(source, strict=True)


def records(path):
    normalized_rows = (tuple(field.strip() for field in row) for row in rows(path))
    lines = (row for row in normalized_rows if any(row))
    header = next(lines)
    for row in lines:
        yield dict(zip(header, row, strict=True))


def call_key(value):
    number, author, year, volume, copy = CALL_NUMBER.fullmatch(value).groups()
    return Decimal(number), author.casefold(), int(year), int(volume or 0), int(copy or 1)


def csv_text(rows):
    output = io.StringIO()
    csv.writer(output, lineterminator="\n").writerows(rows)
    return output.getvalue()


def expected_report(case_folder):
    catalog = {item["Barcode"]: item for item in records(case_folder / CATALOG)}
    scans = [
        (path.name, row_number, row)
        for path in sorted(case_folder.glob("Shelf scan [0-9][0-9].csv"))
        for row_number, row in enumerate(records(path), 1)
    ]
    collection = scans[0][2]["Collection"]
    if any(row["Collection"] != collection for _, _, row in scans):
        raise ValueError("The scan files must cover one collection")

    findings = [HEADER]
    seen = set()
    prior_barcode, prior_key = "", None
    for filename, row_number, scan in scans:
        barcode = scan["Barcode"]
        item = catalog.get(barcode)
        scan_fields = (barcode, item["Title"] if item else "", filename, str(row_number))
        if barcode in seen:
            findings.append(("Duplicate scan", *scan_fields, ""))
            continue
        seen.add(barcode)
        if item is None:
            findings.append(("Unknown barcode", *scan_fields, ""))
            continue
        if item["Collection"] != collection:
            findings.append(("Wrong collection", *scan_fields, ""))
            continue
        if item["Status"] != "Available":
            findings.append(("Status mismatch", *scan_fields, ""))
        key = call_key(item["Call Number"])
        if prior_key is not None and key < prior_key:
            findings.append(("Out of order", *scan_fields, prior_barcode))
        prior_barcode, prior_key = barcode, key

    for barcode in sorted(catalog.keys() - seen):
        item = catalog[barcode]
        if item["Collection"] == collection and item["Status"] == "Available":
            findings.append(("Missing from scan", barcode, item["Title"], "", "", ""))
    return {REPORT: csv_text(findings)}


def check_report(run, case_folder, expected):
    workspace = Path(run) / "workspace"
    for original in sorted(case_folder.glob("*.csv")):
        copy = workspace / original.name
        if not copy.is_file() or copy.read_bytes() != original.read_bytes():
            return {"correct": False, "reason": f"The input {original.name} was removed or changed."}

    report = workspace / REPORT
    if not report.is_file():
        return {"correct": False, "reason": f"{REPORT} is missing."}
    try:
        actual = list(rows(report))
    except (UnicodeError, csv.Error) as error:
        return {"correct": False, "reason": f"{REPORT} is not valid UTF-8 CSV: {error}."}

    wanted = csv.reader(io.StringIO(expected[REPORT]))
    for index, (found, target) in enumerate(zip_longest(actual, wanted), 1):
        if found is None:
            return {"correct": False, "reason": f"Row {index} is missing: expected {csv_text([target]).rstrip()!r}."}
        if target is None:
            return {"correct": False, "reason": f"Unexpected row {index}: {csv_text([found]).rstrip()!r}."}
        if found != target:
            return {
                "correct": False,
                "reason": f"Row {index}: found {csv_text([found]).removesuffix('\n')!r}, expected {csv_text([target]).removesuffix('\n')!r}.",
            }
    return {"correct": True, "reason": "The shelf audit matches the catalog and scan exports."}
