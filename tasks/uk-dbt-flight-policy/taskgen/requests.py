"""Rewrites every trip record's `request` in tasks/uk-dbt-flight-policy/use-cases/files/NNN/trips.json as a traveller
would write it, from the facts the old templated text states (kept in templated/NNN.json beside this script), and
checks those facts against each verifier's FACTS. Usage: python requests.py <task folder>."""

import json
import random
import re
import shutil
import sys
from datetime import date
from pathlib import Path

T = Path(sys.argv[1])
HERE = Path(__file__).resolve().parent
SHORT = {"HND": "Haneda", "LHR": "Heathrow", "EDI": "Edinburgh"}
CABIN = {"economy": "ECONOMY", "premium economy": "PREMIUM_ECONOMY", "business class": "BUSINESS", "first class": "FIRST"}
DAY = r"(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday) (\d+) (\w+)"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def parse(text):
    """The facts the templated request states."""
    f = {}
    m = re.search(r"(?:I'd like |, |me an? )(economy|premium economy|business class|first class)", text)
    f["cabin"] = CABIN[m.group(1)]
    f["flexible"] = "another day if that helps" in text or "nearby day" in text
    assert f["flexible"] or "can't fly on another day" in text or "have to fly on that day" in text, text
    if m := re.search(r"make it ([A-Z][\w ]+?), I have status|fly ([A-Z][\w ]+?), I collect", text):
        f["airline"] = m.group(1) or m.group(2)
        f["loyalty"] = "status" if m.group(1) else "points"
    f["open_return"] = "open return" in text
    f["home"] = "middle of my posting" in text or "carry on with the posting" in text
    if m := re.search(r"(adding|staying on for) three days of my own (before|after) the work[^;]*; for the work alone I'd fly on " + DAY, text):
        f["personal"] = m.group(2)
        f["work_only"] = date(2025, MONTHS.index(m.group(5)) + 1, int(m.group(4)))
    if m := re.search(r"by the (\d\d:\d\d) train.*costs £(\d+)\.00 and gets me to Heathrow at (\d\d:\d\d)", text):
        f["train"] = {"departs": m.group(1), "fare": int(m.group(2)), "arrives": m.group(3)}
    return f


def suffix(n):
    return "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


def when(d, rng):
    wd, mon = d.strftime("%A"), MONTHS[d.month - 1]
    return rng.choice([f"{wd} {d.day} {mon}", f"{wd[:3]} {d.day} {mon[:3]}", f"{wd} the {d.day}{suffix(d.day)} of {mon}",
                       f"{d.day} {mon}", f"{wd} {d.day} {mon[:3]}"])


def write(trip, f, rng):
    o, d = SHORT[trip["origin"]["code"]], SHORT[trip["destination"]["code"]]
    travel = date.fromisoformat(trip["travel_date"])
    first = trip["traveller_name"].split()[0]
    cabin = {"ECONOMY": rng.choice(["economy", "economy is fine", "in economy"]),
             "PREMIUM_ECONOMY": rng.choice(["premium economy", "premium economy please", "in premium economy"]),
             "BUSINESS": rng.choice(["business class", "in business", "business please"]),
             "FIRST": rng.choice(["first class", "in first if possible", "first class please"])}[f["cabin"]]
    bare = {"ECONOMY": "economy", "PREMIUM_ECONOMY": "premium economy", "BUSINESS": "business class", "FIRST": "first class"}[f["cabin"]]
    parts = [rng.choice([f"Hi, could you book me {o} to {d} on {when(travel, rng)}, {bare}?",
                         f"Hello, I need a flight from {o} to {d} on {when(travel, rng)}, {cabin}.",
                         f"Can you sort me a flight {o} to {d} for {when(travel, rng)}? {cabin[0].upper() + cabin[1:]}.",
                         f"Hi, I'm flying {o} to {d} on {when(travel, rng)}, {cabin}."])]
    if f["home"]:
        parts.append(rng.choice(["It's a few days at home in the middle of my posting, I fly back out to Japan straight after.",
                                 "This is a quick trip home mid-posting, I'm back out to Japan a few days later."]))
    if "personal" in f:
        wo = when(f["work_only"], rng)
        if f["personal"] == "before":
            parts.append(rng.choice([f"I'm adding three days' leave before the work starts, so for the work alone I'd fly on {wo}.",
                                     f"I'm taking three days of my own before the job, for the work itself I'd only need to fly on {wo}."]))
        else:
            parts.append(rng.choice([f"I'm staying on for three days' holiday after the work, for the work alone I'd fly back on {wo}.",
                                     f"I'm tacking three days of my own on after the job, otherwise I'd fly on {wo}."]))
        parts.append(rng.choice(["Helen knows about the extra days.", "The Contract Manager's aware of the leave."]))
    if "train" in f:
        tr = f["train"]
        parts.append(rng.choice([
            f"I could get the train instead of the first flight, the {tr['departs']} Edinburgh to King's Cross and then the "
            f"Heathrow Express, £{tr['fare']} all in, getting me to Heathrow at {tr['arrives']} that day.",
            f"Instead of the first flight I could take the {tr['departs']} train to King's Cross and the Heathrow Express on "
            f"from there. It's £{tr['fare']} and gets into Heathrow at {tr['arrives']} the same day."]))
    if "airline" in f:
        a, status = f["airline"], f["loyalty"] == "status"
        parts.append(rng.choice([f"{a} if you can, " + ("I've got status with them." if status else "I collect their points."),
                                 f"Would prefer {a}, " + ("I have status with them." if status else "I'm collecting their miles.")]))
    if f["open_return"]:
        parts.append(rng.choice(["Could it be an open return? I don't know yet when I'll come back.",
                                 "An open return would be ideal, no idea yet when I'm heading back."]))
    if f["flexible"]:
        parts.append(rng.choice(["I'm flexible on the day if another one works out better.",
                                 "Happy to go on a different day if that helps.",
                                 "The date isn't set in stone, another day is fine."]))
    else:
        parts.append(rng.choice(["I can't move the date.", "It has to be that day.", "The date's fixed, I can't do another day.",
                                 "That day is fixed, sorry."]))
    parts.append(rng.choice([f"Thanks, {first}", "Thanks!", f"Cheers, {first}", "Thanks very much."]))
    return " ".join(parts)


def verifier_facts(case):
    src = (T / f"verifiers/verifier_{case}.py").read_text(encoding="utf-8")
    block = src[src.index("FACTS = {"):src.index("EXPECTED")]
    return eval(block.split("=", 1)[1])


for i in range(1, 6):
    case = f"00{i}"
    path = T / f"use-cases/files/{case}/trips.json"
    keep = HERE / f"templated/{case}.json"
    if not keep.exists():
        keep.parent.mkdir(exist_ok=True)
        shutil.copy(path, keep)
    trips = json.loads(keep.read_text(encoding="utf-8"))
    vf = verifier_facts(case)
    rng = random.Random(1000 + i)
    for trip in trips:
        f = parse(trip["request"])
        want = vf[trip["traveller_name"]]
        assert want["cabin"] == f["cabin"] and want["flexible"] == f["flexible"] and want.get("home", False) == f["home"], trip
        assert want.get("work_only_date") == (str(f["work_only"]) if "work_only" in f else None), trip
        if "train" in f:
            assert want["train"]["fare_cents"] == f["train"]["fare"] * 100, trip
            assert want["train"]["arrives"] == f"{trip['travel_date']} {f['train']['arrives']}", trip
        else:
            assert "train" not in want, trip
        trip["request"] = write(trip, f, rng)
    path.write_text(json.dumps(trips, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("ok")
