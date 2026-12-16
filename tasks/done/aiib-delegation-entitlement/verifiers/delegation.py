"""The five cases' shared solver: reads the staff directory, the unit list and the travel desk's quote as the
person has them, turns them into the student's fixtures and runs the student's oracle (rules.py) on them."""

import csv
import json
import re
from pathlib import Path

import rules

CASES = Path(__file__).resolve().parent.parent / "use-cases"
GRADES = {grade.replace("_", " ").title(): grade for grade in rules.GRADES}
EXECUTIVE_COMMITTEE = ("General Counsel", "Chief Financial Officer", "Chief Risk Officer")
CEIU = "Complaints-resolution, Evaluation and Integrity Unit"
FLIGHT = re.compile(r"flight time (\d+)h(\d\d)")
FARE = re.compile(r"(Economy|Business|First) (?:USD ([\d,]+\.\d\d)|not offered)")


def senior_role(person, units):
    """The handbook's senior role a directory row gives: by its title, or as the head of the CEIU."""
    title = person["Position Title"]
    if title == "President":
        return "president"
    if title.startswith("Vice President"):
        return "vice_president"
    if title in EXECUTIVE_COMMITTEE:
        return "executive_committee"
    if any(unit["Unit Name"] == CEIU and unit["Head (Staff No.)"] == person["Staff No."] for unit in units):
        return "ceiu_head"
    return None


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def org(folder):
    """The student's org chart (people and units) from staff_directory.csv and org_units.csv."""
    staff, units = read_csv(folder / "staff_directory.csv"), read_csv(folder / "org_units.csv")
    people = {
        row["Staff No."]: {
            "person_id": row["Staff No."],
            "name": row["Name"],
            "title": row["Position Title"],
            "grade": GRADES[row["Grade"]],
            "business_unit": row["Unit"],
            "reports_to": row["Reports To (Staff No.)"] or None,
            "senior_role": senior_role(row, units),
        }
        for row in staff
    }
    return {
        "people": people,
        "units": {
            row["Unit Code"]: {
                "unit_id": row["Unit Code"],
                "name": row["Unit Name"],
                "head_id": row["Head (Staff No.)"],
                "budget_holder_id": row["Budget Holder (Staff No.)"],
            }
            for row in units
        },
    }


def cents(text):
    return round(float(text.replace(",", "")) * 100)


def quoted_options(path):
    """The quote's options: each {"travelers": [names], "legs": [in-air minutes], "fares": {cabin: cents or None}}."""
    options = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("Travellers: "):
            options.append({"travelers": line.removeprefix("Travellers: ").split(", "), "legs": [], "fares": {}})
        elif match := FLIGHT.search(line):
            options[-1]["legs"].append(int(match[1]) * 60 + int(match[2]))
        elif FARE.match(line.strip()):
            options[-1]["fares"] = {cabin.lower(): fare and cents(fare) for cabin, fare in FARE.findall(line)}
    return options


def world(folder, options):
    """The student's world: the org chart, and one itinerary per option with its legs as segments."""
    built = {**org(folder), "segments": {}, "itineraries": {}}
    for number, option in enumerate(options, 1):
        ids = [f"S{number}-{leg}" for leg in range(len(option["legs"]))]
        for segment_id, minutes in zip(ids, option["legs"]):
            built["segments"][segment_id] = {"segment_id": segment_id, "in_air_minutes": minutes}
        built["itineraries"][f"I{number}"] = {"itinerary_id": f"I{number}", "segment_ids": ids, "fares_cents": option["fares"]}
    return built


def solve(folder, options, planning_unit, travelers):
    """The answer's lines for ``travelers`` [(name, purpose, requested cabin)], each on the option naming them."""
    chart = world(folder, options)
    by_name = {person["name"]: person_id for person_id, person in chart["people"].items()}
    itinerary = {name: f"I{number}" for number, option in enumerate(options, 1) for name in option["travelers"]}
    scenario = {"planning_unit": planning_unit}
    lines = []
    for name, purpose, requested in travelers:
        member = {"traveler_id": by_name[name], "trip_purpose": purpose, "requested_cabin": requested, "itinerary_id": itinerary[name]}
        entry = rules.entitlement(chart, scenario, member)
        pays = entry["cost_differential_cents"]
        holder = entry["budget_holder_approver_id"]
        lines.append(
            " | ".join(
                [
                    name,
                    entry["entitled_cabin"],
                    str(entry["upgrade_levels"]),
                    "-" if pays is None else f"{pays // 100}.{pays % 100:02d}",
                    chart["people"][entry["pre_trip_approver_id"]]["name"],
                    "-" if holder is None else chart["people"][holder]["name"],
                ]
            )
        )
    return lines


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" | ".join(cell.strip() for cell in line.split("|")) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    """Right when the answer holds exactly the expected lines, in any order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for line in lines:
        if line not in expected:
            return {"correct": False, "reason": f"the answer has the line {line!r}, which is not one of {expected!r}"}
    for line in expected:
        if lines.count(line) != 1:
            return {"correct": False, "reason": f"the answer holds the line {line!r} {lines.count(line)} times, not once"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every traveler's line is right"}
