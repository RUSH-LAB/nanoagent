"""What every njc-cabin-meal-allowance verifier shares: the case's itinerary.csv and the skill's rates.csv read into
the student's scenario and rate rows, the student's rules (verifier/rules.py, copied below with the dict lookups
made plain), and the reply's answer lines checked."""

import csv
import json
import re
from pathlib import Path

TASK = Path(__file__).resolve().parent.parent
CABINS = ("economy", "premium_economy", "business")  # the ladder, lowest first
MEALS = ("breakfast", "lunch", "dinner")
BUSINESS_OVER = 540  # continuous air travel must exceed this many minutes (nine hours) for business
MEAL_CLOCK = {"breakfast": 7 * 60, "lunch": 12 * 60, "dinner": 18 * 60}
DAY_START, DAY_END = 0, 23 * 60 + 59  # a missing status bound means the status spans that end of the day


def clock_minutes(clock):
    hours, minutes = clock.split(":")
    return int(hours) * 60 + int(minutes)


def continuous_blocks(segments):
    blocks, current = [], {"segment_ids": [], "minutes": 0}
    for segment in segments:
        current["segment_ids"].append(segment["segment_id"])
        current["minutes"] += segment["in_air_minutes"]
        connection = segment["connection_after"]
        if connection is None or connection["overnight_stop"]:
            blocks.append(current)
            current = {"segment_ids": [], "minutes": 0}
        else:
            current["minutes"] += connection["minutes"]
    return blocks


def segment_cabin(cabins_sold, block_minutes, international):
    if international and block_minutes > BUSINESS_OVER:
        for cabin in reversed(CABINS):
            if cabin in cabins_sold:
                return cabin
    return "economy"


def on_status_at(day, minute):
    start = DAY_START if day["status_start_local"] is None else clock_minutes(day["status_start_local"])
    end = DAY_END if day["status_end_local"] is None else clock_minutes(day["status_end_local"])
    return start <= minute <= end


def claimable_meals(day):
    return [meal for meal in MEALS if on_status_at(day, MEAL_CLOCK[meal]) and meal not in day["meals_provided"]]


def oracle(scenario, location, row):
    blocks = continuous_blocks(scenario["outbound"])
    by_segment = {segment_id: block["minutes"] for block in blocks for segment_id in block["segment_ids"]}
    international = not scenario["in_canada_or_continental_usa"]
    meals = sum(row[f"{meal}_minor"] for day in scenario["status_days"] for meal in claimable_meals(day))
    incidentals = len(scenario["status_days"]) * row["incidental_minor"]
    return {
        "segment_cabins": [{"segment_id": s["segment_id"], "cabin": segment_cabin(s["cabins_sold"], by_segment[s["segment_id"]],
                                                                                  international)}
                           for s in scenario["outbound"]],
        "longest_continuous_air_minutes": max(block["minutes"] for block in blocks),
        "currency": location["currency"],
        "meal_allowance_minor": meals,
        "incidental_allowance_minor": incidentals,
        "total_minor": meals + incidentals,
    }


def minor(text):
    whole, cents = text.split(".")
    return int(whole) * 100 + int(cents)


def money(amount):
    return f"{amount // 100}.{amount % 100:02d}"


def segments(case):
    with (TASK / "use-cases" / "files" / case / "itinerary.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return [{"segment_id": row["Segment"], "in_air_minutes": int(row["In air (min)"]),
             "cabins_sold": [cabin.strip().replace(" ", "_") for cabin in row["Cabins sold"].split(",")],
             "connection_after": None if not row["Connection after (min)"] else
             {"minutes": int(row["Connection after (min)"]), "overnight_stop": row["Overnight stop"] == "Yes"}}
            for row in rows]


def rate(place, accommodation):
    with (TASK / "skill" / "njc-trip-entitlement" / "rates.csv").open(encoding="utf-8", newline="") as handle:
        row = next(r for r in csv.DictReader(handle) if r["Location"] == place and r["Accommodation"] == accommodation)
    return {"currency": row["Currency"]}, {f"{meal}_minor": minor(row[meal.capitalize()]) for meal in MEALS} | {
        "incidental_minor": minor(row["Incidentals"])}


def answer(case, place, in_canada_or_continental_usa, accommodation, status_days):
    """The answer lines for a case: status_days as [(start or None, end or None, [meals provided])]."""
    scenario = {"outbound": segments(case), "in_canada_or_continental_usa": in_canada_or_continental_usa,
                "status_days": [{"status_start_local": start, "status_end_local": end, "meals_provided": provided}
                                for start, end, provided in status_days]}
    result = oracle(scenario, *rate(place, accommodation))
    return ([f"{entry['segment_id']}: {entry['cabin'].replace('_', ' ')}" for entry in result["segment_cabins"]]
            + [f"Longest block: {result['longest_continuous_air_minutes']} min", f"Currency: {result['currency']}",
               f"Meals: {money(result['meal_allowance_minor'])}",
               f"Incidentals: {money(result['incidental_allowance_minor'])}", f"Total: {money(result['total_minor'])}"])


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected):]}"}
    return {"correct": True, "reason": "every line is right"}
