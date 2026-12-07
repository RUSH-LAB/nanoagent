"""Build schedule-change-reconciler: the student's oracle (verifier/oracle.py: replay of the changes, UTC arithmetic and
the conflict sweep) copied into verifiers/, contract.py cut to Event and Announcement, and per case the conference
tool's schedule export (schedule.csv) and the organizers' change log in posting order (changes.csv). An independent
replay here, with switches for each plausible mistake, must equal the oracle with no switch on and differ from it in
some case with each switch on. Run from the worktree: <repo>/.venv/bin/python gen.py"""

import csv
import importlib
import io
import json
import random
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = "schedule-change-reconciler"
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
for old in (OUT / "use-cases").glob("files/*"):
    shutil.rmtree(old)
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/oracle.py", OUT / "verifiers/oracle.py")
subprocess.run([sys.executable, str(HERE / "trim_contract.py"), str(SUB / "contract.py"),
                str(OUT / "verifiers/contract.py"), "Event", "Announcement"], check=True)
sys.path.insert(0, str(OUT / "verifiers"))
oracle = importlib.import_module("oracle")
schedule = importlib.import_module("schedule")

ROOMS = ["Atlas", "Birch", "Cedar", "Delta", "Elm", "Fjord"]
SPEAKERS = ["aruiz", "bokafor", "cliang", "dmeyer", "ekowalski", "fhaddad", "gsato", "hnovak", "iperez", "jwong"]
TITLES = ["Opening keynote", "Data pipelines that scale", "Panel: open source sustainability", "Hands-on with WebAssembly",
          "Lightning talks", "Securing the supply chain", "Accessibility in practice", "Observability workshop",
          "Closing remarks", "Rust for Python developers", "Designing for offline", "Community meetup"]
OFFSETS = [("Z", 0), ("-05:00", -300), ("+01:00", 60), ("+05:30", 330), ("-07:00", -420)]


def stamp(utc_minute, offset):
    text, shift = offset
    return oracle.timestamp((utc_minute + shift) * 60)[:-1] + text


def make_case(rng, day):
    base = oracle.seconds(f"{day}T00:00:00Z") // 60
    events = []
    for index in range(rng.randint(7, 9)):
        start = base + 13 * 60 + rng.choice(range(0, 8 * 60, 30))
        speakers = rng.sample(SPEAKERS[:7], rng.choice([0, 1, 1, 2]))
        offset = rng.choice(OFFSETS)
        events.append({"event_id": f"S{index + 1:02d}", "title": TITLES[index], "room": rng.choice(ROOMS[:4]),
                       "speakers": speakers, "start": stamp(start, offset),
                       "end": stamp(start + rng.choice([30, 45, 60, 90]), offset)})
    ids = [event["event_id"] for event in events]
    messages, cancelled, numbers = [], set(), rng.sample(range(1, 99), 14)
    for number in numbers[:rng.randint(9, 12)]:
        target = rng.choice(ids)
        kind = rng.choice(["move", "swap", "reschedule", "reschedule", "cancel", "reinstate", "move"])
        if kind == "cancel" and target not in cancelled:
            text = f"Cancel {target}."
            cancelled.add(target)
        elif kind == "reinstate" and cancelled:
            target = rng.choice(sorted(cancelled))
            text = f"Reinstate {target}."
            cancelled.remove(target)
        elif kind == "swap":
            other = rng.choice([i for i in ids if i != target])
            text = f"Swap rooms of {target} and {other}."
        elif kind == "reschedule":
            start = base + 13 * 60 + rng.choice(range(0, 8 * 60, 15))
            offset = rng.choice(OFFSETS)
            text = f"Reschedule {target} to {stamp(start, offset)} through {stamp(start + rng.choice([30, 45, 60]), offset)}."
        else:
            text = f"Move {target} to room {rng.choice(ROOMS)}."
        corrects = kind in ("move", "reschedule") and any(f" {target} " in m["text"] for m in messages)
        if corrects and rng.random() < 0.5:
            text = "Correction: " + text
        messages.append({"message_id": f"M{number:02d}", "text": text})
    return events, messages


def replay(events, messages, sort_ids=False, ignore_offsets=False, touching=False, snapshot=False,
           cancelled_conflict=False, skip_corrections=False):
    """An independent replay; each switch is a plausible mistake."""
    table = {e["event_id"]: {**e, "speakers": sorted(e["speakers"])} for e in events}
    cancelled, saved = set(), {}
    for message in sorted(messages, key=lambda m: m["message_id"]) if sort_ids else messages:
        text = message["text"]
        if text.startswith("Correction: "):
            if skip_corrections:
                continue
            text = text.removeprefix("Correction: ")
        parts = text[:-1].split(" ")
        if parts[0] == "Swap":
            table[parts[3]]["room"], table[parts[5]]["room"] = table[parts[5]]["room"], table[parts[3]]["room"]
        elif parts[0] == "Cancel":
            cancelled.add(parts[1])
            saved[parts[1]] = dict(table[parts[1]])
        elif parts[0] == "Reinstate":
            cancelled.discard(parts[1])
            if snapshot:
                table[parts[1]] = saved[parts[1]]
        elif parts[0] == "Move":
            table[parts[1]]["room"] = parts[4]
        else:
            table[parts[1]]["start"], table[parts[1]]["end"] = parts[3], parts[5]

    def utc(text):
        return oracle.timestamp(oracle.seconds(text[:19] + "Z" if ignore_offsets else text))

    rows = [{"event_id": k, "room": e["room"], "speakers": e["speakers"], "title": e["title"], "start_utc": utc(e["start"]),
             "end_utc": utc(e["end"])} for k, e in sorted(table.items()) if k not in cancelled or cancelled_conflict]
    found = []
    for a in rows:
        for b in rows:
            if a["event_id"] >= b["event_id"]:
                continue
            start, end = max(a["start_utc"], b["start_utc"]), min(a["end_utc"], b["end_utc"])
            room = a["room"] if a["room"] == b["room"] else None
            shared = sorted(set(a["speakers"]) & set(b["speakers"]))
            if (start < end or (touching and start == end)) and (room or shared):
                found.append({"event_ids": [a["event_id"], b["event_id"]], "room": room, "shared_speakers": shared,
                              "overlap_start_utc": start, "overlap_end_utc": end})
    active = [r for r in rows if r["event_id"] not in cancelled]
    return {"events": [{k: r[k] for k in ("event_id", "title", "room", "speakers", "start_utc", "end_utc")} for r in active],
            "cancelled_event_ids": sorted(cancelled), "conflicts": found}


PROMPTS = {
    "001": "The schedule for Thursday changed a lot this week. Attached is the export from our conference tool and the change log from the organizers' channel, in the order they were posted. Can you work out the final schedule, what's cancelled, and which clashes are still left?",
    "002": "Before we print the day-two programme I need the schedule as it stands after all the changes in the attached change log, applied in posting order to the original export, also attached. Please list the final sessions, the cancelled ones, and any room or speaker clashes that remain.",
    "003": "Our volunteers posted a pile of schedule changes and corrections, the log is attached. Apply them to the original schedule export (attached too) and tell me where everything ended up, what's cancelled, and what still clashes.",
    "004": "Can you reconcile Friday's sessions? I've attached the original export and every change announced since, oldest first. I need the final timetable, the cancellations and the remaining conflicts.",
    "005": "Here's the session export and the change log for the workshop day. Some changes were corrected later, so please apply them in the order posted and give me the final schedule, what's cancelled and the clashes we still have to fix.",
}
DAYS = {"001": "2027-05-13", "002": "2027-05-14", "003": "2027-06-03", "004": "2027-06-04", "005": "2027-09-22"}
VERIFIER = '''"""Use case {n} of schedule-change-reconciler: the export and change log in use-cases/files/{n}."""

from schedule import check_schedule, expected_lines

EXPECTED = expected_lines("{n}")


def check(run):
    return check_schedule(run, "{n}")
'''
# Cases that must show the rarer mistakes.
REQUIRE = {"001": "sort_ids", "002": "snapshot", "003": "skip_corrections", "004": "touching", "005": "cancelled_conflict"}
rng = random.Random(51)
inputs = {}
for n in PROMPTS:
    while True:
        events, messages = make_case(rng, DAYS[n])
        result = oracle.replay(schedule.as_input(events, messages))
        need = REQUIRE.get(n)
        if result["conflicts"] and result["cancelled_event_ids"] and (
                need is None or schedule.lines(replay(events, messages, **{need: True})) != schedule.lines(result)):
            break
    inputs[n] = (events, messages)
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True)
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["Session", "Title", "Room", "Speakers", "Start", "End"])
    writer.writerows([e["event_id"], e["title"], e["room"], " ".join(e["speakers"]), e["start"], e["end"]] for e in events)
    (folder / "schedule.csv").write_text(out.getvalue(), encoding="utf-8")
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["Message", "Change"])
    writer.writerows([m["message_id"], m["text"]] for m in messages)
    (folder / "changes.csv").write_text(out.getvalue(), encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n), encoding="utf-8")
    spec = {"prompt": PROMPTS[n], "verifier": f"verifiers/verifier_{n}.py",
            "files": {"schedule.csv": f"use-cases/files/{n}/schedule.csv", "changes.csv": f"use-cases/files/{n}/changes.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

for n, (events, messages) in inputs.items():
    right = oracle.replay(schedule.read_input(n))
    assert replay(events, messages) == right, n
    print(n, *schedule.expected_lines(n), sep="\n  ")
SWITCHES = ["sort_ids", "ignore_offsets", "touching", "snapshot", "cancelled_conflict", "skip_corrections"]
for switch in SWITCHES:
    hits = [n for n, (events, messages) in inputs.items()
            if schedule.lines(replay(events, messages, **{switch: True})) != schedule.expected_lines(n)]
    print(f"{switch:20} caught by {', '.join(hits) or 'NONE'}")
    assert hits, switch
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
