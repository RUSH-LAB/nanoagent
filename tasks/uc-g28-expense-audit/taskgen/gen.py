"""Writes uc-g28-expense-audit's expense report exports (from the student's hand-made scenarios), use cases and
verifiers, and checks that no case is degenerate.

python3 gen.py <task folder>
"""

import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import rules  # noqa: E402
from audit import CATEGORY, FILES, INCURRED, JUSTIFICATION, answer  # noqa: E402

SCENARIOS = task.parent.parent / "submissions/uc-g28-expense-audit/src/plugin/data/scenarios"
NAME = {v: k for k, v in CATEGORY.items()}
FOR = {v: k for k, v in INCURRED.items()}
WHY = {v: k for k, v in JUSTIFICATION.items()}
HEADER = ["Line", "Date", "Expense Type", "Vendor", "Amount", "Receipt ID", "Business/Personal", "Nights",
          "Nightly Rate", "Taxes & Fees", "Conference Hotel", "Price Comparison", "Cabin", "Coach Fare",
          "Cabin Justification"]


def money(c):
    return f"${c / 100:,.2f}"


def us_date(iso):
    year, month, day = iso.split("-")
    return f"{month}/{day}/{year}"


def when(stamp):
    moment = datetime.strptime(stamp, "%Y-%m-%dT%H:%M")
    return f"{moment:%A} {moment:%B} {moment.day} at {moment:%-I:%M} {moment:%p}".replace("AM", "am").replace("PM", "pm")


def write_export(case, name, scenario):
    (FILES / case).mkdir(parents=True, exist_ok=True)
    with (FILES / case / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(HEADER)
        for line in scenario["lines"]:
            lodging, air = line["lodging"] or {}, line["airfare"] or {}
            writer.writerow([
                line["line_id"], us_date(line["date"]), NAME[line["category"]], line["merchant"],
                money(line["amount_cents"]), line["receipt_id"] or "", FOR[line["incurred_for"]],
                lodging.get("nights", ""), money(lodging["nightly_rate_cents"]) if lodging else "",
                money(lodging["taxes_and_fees_cents"]) if lodging else "",
                ("Yes" if lodging["conference_hotel"] else "No") if lodging else "",
                ("Yes" if lodging["price_comparison_attached"] else "No") if lodging else "",
                air.get("cabin", "").title(), money(air["coach_fare_cents"]) if air else "",
                WHY[air["cabin_justification"]] if air else "",
            ])


# Each message in its own form, from the same facts: {dep} and {ret} are the trip's departure and return (local),
# {pd} the combined federal per diem, {note} the traveler's note.
OPENINGS = {
    "001": ("san-diego-entomologist",
            "Can you audit this travel report against G-28 for me? It's Dr. Priya Raman's trip to the entomology"
            " meeting in San Diego, export attached. She left {dep} and got back {ret}. The combined federal per diem"
            " for San Diego is ${pd} a day, if that matters. Her note on the report:\n\n\"{note}\"\n\nWhich lines don't"
            " get paid in full, and what's the corrected total?"),
    "002": ("boston-keynote-speaker",
            "Next one in my queue, Dr. Elena Hart's keynote trip to Boston. From her travel request: departed {dep},"
            " returned {ret}, combined federal per diem for Boston ${pd} a day. Her comment on the claim reads:\n\n"
            "\"{note}\"\n\nWhat gets cut under G-28, and what do we actually reimburse?"),
    "003": ("san-francisco-archivist",
            "Rafael Ortiz, archive research in San Francisco, out {dep} and back {ret}. Per diem there is ${pd}."
            " Report attached, and he wrote this on it: \"{note}\" Can you run it against G-28 and tell me which lines get cut or"
            " reduced and the total after the audit?"),
    "004": ("portland-visiting-lecturer",
            "I need a G-28 audit of Dr. Samuel Okafor's summer lecture series stay in Portland. The export is"
            " attached. He flew out {dep} and flew back {ret}, and Portland's combined federal per diem is ${pd} a"
            " day.\n\nHe added this note to the report:\n\n\"{note}\"\n\nPlease list the lines we won't pay in full"
            " and give me the corrected total."),
    "005": ("phoenix-admissions-counselor",
            "Quick one: Devon Clarke's trip to the admissions forum in Phoenix, report attached. Left {dep}, back"
            " {ret}. Phoenix per diem is ${pd} a day.\n\nDevon's note: \"{note}\"\n\nUnder G-28, which lines don't"
            " get paid in full, and what's the total?"),
}

inputs = {}
for case, (scenario_id, opening) in OPENINGS.items():
    scenario = json.loads((SCENARIOS / f"{scenario_id}.json").read_text())
    name = f"expense_report_{scenario['report_id']}.csv"
    write_export(case, name, scenario)
    per_diem = scenario["federal_combined_per_diem_cents"] / 100
    note = re.sub(r"; (\w)", lambda m: ". " + m.group(1).upper(), scenario["request_text"])
    prompt = (opening.replace("{dep}", when(scenario["departure_local"])).replace("{ret}", when(scenario["return_local"]))
              .replace("{pd}", f"{per_diem:g}").replace("{note}", note))
    args = (case, name, scenario["departure_local"], scenario["return_local"], per_diem)
    inputs[case] = args
    (task / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {name: f"use-cases/files/{case}/{name}"}},
        indent=2, ensure_ascii=False) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of uc-g28-expense-audit: the lines not paid in full and the corrected total."""\n\n'
        "from audit import answer, check_answer\n\n"
        "# The trip's departure and return (local) and the combined federal per diem the prompt states.\n"
        f"EXPECTED = answer({args!r}[0], {name!r}, {args[2]!r}, {args[3]!r}, {per_diem!r})\n\n\n"
        "def check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, answer(*args))


def changes(label, **patch):
    def mistaken(*args):
        saved = {k: getattr(rules, k) for k in patch}
        for k, v in patch.items():
            setattr(rules, k, v)
        try:
            return answer(*args)
        finally:
            for k, v in saved.items():
                setattr(rules, k, v)
    found = [case for case, args in inputs.items() if mistaken(*args) != answer(*args)]
    assert found, label
    print(f"{label}: changes cases {found}")


real_gate, real_lodging, real_air, real_regime = rules.gate, rules.lodging_result, rules.airfare_result, rules.regime
changes("M&IE capped at the federal per diem, as travelers argue", MIE_CAP_CENTS=27500)
changes("a receipt only above $75", RECEIPT_FROM_CENTS=7501, HOST_GIFT_RECEIPT_FROM_CENTS=2501)
changes("duplicates paid", gate=lambda lines: {k: v for k, v in real_gate(lines).items() if v[0] != "duplicate_line"})
changes("personal and companion lines paid",
        gate=lambda lines: {k: v for k, v in real_gate(lines).items() if v[0] != "personal_expense"})
changes("an unreceipted lodging line still an overnight stay",
        gate=lambda lines: {k: v for k, v in real_gate(lines).items()
                            if not (v[0] == "missing_receipt" and any(x["line_id"] == k and x["category"] == "lodging"
                                                                      for x in lines))})
changes("lodging over the cap paid without its taxes",
        lodging_result=lambda line, kind, pd: (lambda r: (r[0] - line["lodging"]["taxes_and_fees_cents"], *r[1:])
                                               if r[1] else r)(real_lodging(line, kind, pd)))
changes("any stated reason allows business class",
        airfare_result=lambda line: (line["amount_cents"], None, "") if line["airfare"]["cabin_justification"] != "none"
        else real_air(line))
changes("an unjustified business fare paid nothing",
        airfare_result=lambda line: (lambda r: (0, *r[1:]) if r[1] else r)(real_air(line)))
changes("a month counted as 30 calendar days",
        regime=lambda report: "long_term" if report["total_trip_minutes"] >= 29 * 1440 else real_regime(report))
changes("tips left out of M&IE, as the traveler argues", MIE=("meal",))
