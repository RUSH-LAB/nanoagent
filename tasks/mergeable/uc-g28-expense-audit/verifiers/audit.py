"""A case's answer lines, computed by the student's rules.audit_lines from the expense report export and the trip
times the prompt states, and the check of a run's answer.

The export has one row per line: Line, Date (MM/DD/YYYY), Expense Type, Vendor, Amount ($), Receipt ID (blank when
no receipt), Business/Personal, then Nights, Nightly Rate, Taxes & Fees, Conference Hotel and Price Comparison for
lodging, and Cabin, Coach Fare and Cabin Justification for airfare.
"""

import csv
import json
import re
from pathlib import Path

from rules import audit_lines
from world import local_minutes

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
CATEGORY = {"Airfare": "airfare", "Lodging": "lodging", "Meals": "meal", "Incidentals": "incidental",
            "Local Transportation": "local_transport", "Registration": "registration", "Gift to Host": "host_gift",
            "Miscellaneous": "miscellaneous"}
INCURRED = {"Business": "business", "Personal (leave day)": "personal_leave_day", "Companion": "companion",
            "Personal": "personal_item"}
JUSTIFICATION = {"": "none", "Only service offered": "only_service_offered",
                 "Coach costlier or longer": "coach_costlier_or_longer",
                 "Overnight, no normal rest": "overnight_no_normal_rest",
                 "Disability or medical need": "disability_or_medical_need",
                 "Chancellor written authorization": "chancellor_written_authorization",
                 "Long flight": "long_flight_duration", "Traveler preference": "traveler_preference"}


def cents(text):
    return round(float(text.replace("$", "").replace(",", "")) * 100)


def iso(date):
    month, day, year = date.split("/")
    return f"{year}-{month}-{day}"


def report(case, name, departure, back, per_diem):
    """The student's report dict from the export, with the trip times (YYYY-MM-DDTHH:MM, local) and the combined
    federal per diem in dollars the prompt states."""
    lines = []
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            category = CATEGORY[row["Expense Type"]]
            lines.append({
                "line_id": row["Line"], "date": iso(row["Date"]), "category": category,
                "amount_cents": cents(row["Amount"]), "receipt_id": row["Receipt ID"] or None,
                "incurred_for": INCURRED[row["Business/Personal"]], "merchant": row["Vendor"],
                "airfare": {"cabin": row["Cabin"].lower(), "coach_fare_cents": cents(row["Coach Fare"]),
                            "cabin_justification": JUSTIFICATION[row["Cabin Justification"]]}
                if category == "airfare" else None,
                "lodging": {"nights": int(row["Nights"]), "nightly_rate_cents": cents(row["Nightly Rate"]),
                            "taxes_and_fees_cents": cents(row["Taxes & Fees"]),
                            "conference_hotel": row["Conference Hotel"] == "Yes",
                            "price_comparison_attached": row["Price Comparison"] == "Yes"}
                if category == "lodging" else None,
            })
    return {"total_trip_minutes": local_minutes(back) - local_minutes(departure),
            "federal_combined_per_diem_cents": round(per_diem * 100), "lines": lines}


def dollars(amount):
    return f"${amount / 100:,.2f}"


def answer(case, name, departure, back, per_diem):
    """`Lxx: reason, pays $x` for every line paid less than claimed, in line order, then `Total: $x`."""
    audited = audit_lines(report(case, name, departure, back, per_diem))
    flagged = [f"{item['line_id']}: {item['reason']}, pays {dollars(item['reimbursable_cents'])}"
               for item in audited if item["reason"] is not None]
    return [*flagged, f"Total: {dollars(sum(item['reimbursable_cents'] for item in audited))}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [re.sub(r"\s+", " ", re.sub(r"\s*,\s+", ", ", re.sub(r"\s*:\s*", ": ", line, count=1))) for line in got]
    for line, want in zip(got, expected):
        if line != want:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "the flagged lines, their amounts and the total are right"}
