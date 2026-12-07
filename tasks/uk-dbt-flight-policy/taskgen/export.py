"""Turns uk-dbt-flight-policy's old files (as committed at ae2cb9da) into what a supplier's travel coordinator has: the
booking tool's export of the searches, search_results.csv, in the column form of the other flight tasks (fares in
pounds), and the request log's export, travel_requests.csv, one row per traveller in the old trips.json order. Then
checks that the new policy.solve gives every case exactly the old answer.

    python3 export.py <repo root> <copy of the old task folder> [write]
"""

import csv
import importlib
import io
import json
import subprocess
import sys
from pathlib import Path

TASK = "uk-dbt-flight-policy"
REPO = Path(sys.argv[1])
OLD = Path(sys.argv[2])
OUT = REPO / "tasks" / TASK
COMMIT = "ae2cb9da"
CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}
SEARCH = ["Option", "Airline", "Cabin", "Fare (GBP)", "Availability", "Refundable", "Direction", "Flight", "From",
          "Departs", "To", "Arrives", "Duration"]
REQUESTS = ["Traveller", "Job title", "From", "To", "Travel date", "Purpose", "Request", "Pre-expense authorisation",
            "Director's authority"]
CASES = ["001", "002", "003", "004", "005"]


def old(case, name):
    return json.loads(subprocess.run(["git", "-C", str(REPO), "show", f"{COMMIT}:tasks/{TASK}/use-cases/files/{case}/{name}"],
                                     check=True, capture_output=True, text=True).stdout)


def table(header, rows):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\r\n")
    writer.writerow(header)
    writer.writerows(rows)
    return out.getvalue()


def search_rows(offers):
    for offer in offers:
        assert offer["trip_type"] == "ONE_WAY" and not offer["return_segments"]
        for segment in offer["segments"]:
            minutes = segment["scheduled_minutes"]
            yield [offer["offer_id"], offer["carrier"], CABIN[offer["cabin"]], f"{offer['fare_cents'] / 100:.2f}",
                   "Available" if offer["seats_available"] else "Sold out", "Yes" if offer["refundable"] else "No",
                   "Outbound", segment["flight_number"], segment["origin"], segment["depart_local"],
                   segment["destination"], segment["arrive_local"], f"{minutes // 60}h {minutes % 60:02d}m"]


def request_rows(trips):
    for trip in trips:
        cabins = {sign_off["role"]: sign_off["cabin"] for sign_off in trip["sign_offs"]}
        assert set(cabins) <= {"CONTRACT_MANAGER", "DBT_DIRECTOR"} and "CONTRACT_MANAGER" in cabins
        yield [trip["traveller_name"], trip["traveller_title"], trip["origin"]["code"], trip["destination"]["code"],
               trip["travel_date"], trip["purpose"], trip["request"], CABIN[cabins["CONTRACT_MANAGER"]],
               CABIN[cabins["DBT_DIRECTOR"]] if "DBT_DIRECTOR" in cabins else ""]


def write():
    for case in CASES:
        folder = OUT / "use-cases/files" / case
        (folder / "search_results.csv").write_text(table(SEARCH, search_rows(old(case, "offers.json"))), encoding="utf-8")
        (folder / "travel_requests.csv").write_text(table(REQUESTS, request_rows(old(case, "trips.json"))), encoding="utf-8")


def answers(folder):
    for name in ["policy", "decision"] + [f"verifier_{n}" for n in CASES]:
        sys.modules.pop(name, None)
    sys.path.insert(0, str(folder / "verifiers"))
    try:
        return {n: importlib.import_module(f"verifier_{n}").EXPECTED for n in CASES}
    finally:
        sys.path.pop(0)


if __name__ == "__main__":
    if sys.argv[3:] == ["write"]:
        write()
    before, after = answers(OLD), answers(OUT)
    for case in CASES:
        assert before[case] == after[case], f"case {case}: {before[case]} != {after[case]}"
        print(f"case {case}: the same {len(after[case])} answer lines")
