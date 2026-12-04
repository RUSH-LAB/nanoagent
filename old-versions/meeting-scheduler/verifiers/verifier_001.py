"""Use case 001 of meeting-scheduler: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/meeting-scheduler/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'case': 0,
                 'receipt': 'meeting-scheduler/case-0.json',
                 'digest': 'e4e6f117bfb3592b8a46d87615f3415982b5807631741670d927f7d83b7f3677',
                 'scheduled': 6},
 'meeting-scheduler/case-0.json': {'case': 0,
                                   'generator': 'meeting-scheduler/1',
                                   'run': '31d8694d6eecf087',
                                   'saved_at': '2026-12-01T00:03:54.505472Z',
                                   'placements': [{'meeting': 'm1', 'day': 'wed', 'start': 9, 'room': 'oak'},
                                                  {'meeting': 'm2',
                                                   'day': 'mon',
                                                   'start': 12,
                                                   'room': 'pine'},
                                                  {'meeting': 'm3', 'day': 'tue', 'start': 15, 'room': 'oak'},
                                                  {'meeting': 'm4', 'day': 'mon', 'start': 13, 'room': 'oak'},
                                                  {'meeting': 'm5', 'day': 'tue', 'start': 16, 'room': 'oak'},
                                                  {'meeting': 'm7',
                                                   'day': 'fri',
                                                   'start': 14,
                                                   'room': 'pine'}],
                                   'scheduled': 6,
                                   'digest': 'e4e6f117bfb3592b8a46d87615f3415982b5807631741670d927f7d83b7f3677'}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import hashlib
    import re
    from pathlib import Path

    workspace = Path(workspace)

    DAYS = ("mon", "tue", "wed", "thu", "fri")
    FIRST_HOUR = 9
    END_HOUR = 17
    ROOMS = ("oak", "pine", "elm")

    WEEK = {
        "case": 0,
        "rooms": [
            {"room": "oak", "capacity": 4},
            {"room": "pine", "capacity": 5},
            {"room": "elm", "capacity": 8}
        ],
        "meetings": [
            {
                "meeting": "m1",
                "attendees": ["Ana", "Cleo"],
                "hours": 1,
                "min_capacity": 3,
                "day": "wed",
                "open": {"wed": [9, 10, 14, 15, 16]},
                "rooms": ["oak", "pine", "elm"],
                "clashes": ["m3", "m6", "m7"]
            },
            {
                "meeting": "m2",
                "attendees": ["Dev", "Gia"],
                "hours": 1,
                "min_capacity": 5,
                "day": None,
                "open": {"mon": [12], "tue": [15, 16], "fri": [14, 15]},
                "rooms": ["pine", "elm"],
                "clashes": ["m3", "m4", "m5", "m6", "m7"]
            },
            {
                "meeting": "m3",
                "attendees": ["Cleo", "Dev", "Gia"],
                "hours": 1,
                "min_capacity": 4,
                "day": "tue",
                "open": {"tue": [15, 16]},
                "rooms": ["oak", "pine", "elm"],
                "clashes": ["m1", "m2", "m4", "m5", "m6", "m7"]
            },
            {
                "meeting": "m4",
                "attendees": ["Ben", "Dev", "Eve", "Finn"],
                "hours": 2,
                "min_capacity": 4,
                "day": "mon",
                "open": {"mon": [12, 13]},
                "rooms": ["oak", "pine", "elm"],
                "clashes": ["m2", "m3", "m5", "m6", "m7"]
            },
            {
                "meeting": "m5",
                "attendees": ["Dev", "Finn", "Gia"],
                "hours": 1,
                "min_capacity": 4,
                "day": "tue",
                "open": {"tue": [15, 16]},
                "rooms": ["oak", "pine", "elm"],
                "clashes": ["m2", "m3", "m4", "m6", "m7"]
            },
            {
                "meeting": "m6",
                "attendees": ["Ana", "Cleo", "Dev", "Gia"],
                "hours": 2,
                "min_capacity": 5,
                "day": None,
                "open": {"tue": [15], "fri": [14]},
                "rooms": ["pine", "elm"],
                "clashes": ["m1", "m2", "m3", "m4", "m5", "m7"]
            },
            {
                "meeting": "m7",
                "attendees": ["Ben", "Cleo", "Finn", "Gia"],
                "hours": 1,
                "min_capacity": 5,
                "day": "fri",
                "open": {"fri": [14, 15]},
                "rooms": ["pine", "elm"],
                "clashes": ["m1", "m2", "m3", "m4", "m5", "m6"]
            }
        ],
        "busy": {
            "Ana": {"mon": [13, 14], "tue": [13, 14], "wed": [11, 12], "thu": [12, 13], "fri": [9, 10, 11, 12, 13]},
            "Ben": {"mon": [15], "tue": [10, 11], "wed": [9, 10], "thu": [10, 16], "fri": [9]},
            "Cleo": {"mon": [11, 13, 14], "tue": [9, 10, 13, 14], "wed": [11, 12, 13], "thu": [15, 16], "fri": [10, 13]},
            "Dev": {"mon": [9, 10, 11, 15, 16], "tue": [10, 11], "wed": [12], "thu": [16], "fri": [9, 10]},
            "Eve": {"mon": [9, 10], "tue": [12, 13, 14], "wed": [10], "thu": [9, 13], "fri": [12]},
            "Finn": {"mon": [11], "tue": [11, 12, 13], "wed": [11, 13, 14, 16], "thu": [11]},
            "Gia": {"mon": [9, 10, 11, 13, 14, 15, 16], "tue": [9, 10, 11, 12, 13, 14], "wed": [9, 10, 11, 12, 13, 14, 15, 16], "thu": [9, 10, 11, 12, 13, 14, 15, 16], "fri": [9, 10, 11, 12, 13, 16]}
        }
    }

    MEETING_NAMES = {meeting["meeting"] for meeting in WEEK["meetings"]}

    def whole(value):
        return isinstance(value, int) and not isinstance(value, bool)

    def receipt_problem(receipt):
        RECEIPT_KEYS = ("case", "generator", "run", "saved_at", "placements", "scheduled", "digest")
        PLACEMENT_KEYS = ("meeting", "day", "start", "room")
        SHA256 = re.compile(r"^[0-9a-f]{64}$")
        RUN = re.compile(r"^[0-9a-f]{16}$")
        STAMP = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z$")

        if not isinstance(receipt, dict) or sorted(receipt) != sorted(RECEIPT_KEYS):
            return "must be a JSON object with exactly " + ", ".join(RECEIPT_KEYS)
        if not whole(receipt["case"]) or not whole(receipt["scheduled"]):
            return "case and scheduled must be whole numbers"
        if not isinstance(receipt["generator"], str):
            return "generator must be a string"
        if not isinstance(receipt["run"], str) or not RUN.match(receipt["run"]):
            return "run must be 16 hex digits"
        if not isinstance(receipt["saved_at"], str) or not STAMP.match(receipt["saved_at"]):
            return "saved_at must be a UTC time as YYYY-MM-DDTHH:MM:SS.ffffffZ"
        if not isinstance(receipt["digest"], str) or not SHA256.match(receipt["digest"]):
            return "digest must be 64 hex digits"
        if not isinstance(receipt["placements"], list):
            return "placements must be a list"
        for placement in receipt["placements"]:
            if not isinstance(placement, dict) or sorted(placement) != sorted(PLACEMENT_KEYS):
                return "each placement must have exactly meeting, day, start, room"
            if placement["meeting"] not in MEETING_NAMES or placement["day"] not in DAYS or placement["room"] not in ROOMS:
                return "placement names an invalid meeting/day/room"
            if not whole(placement["start"]):
                return "start must be a whole hour"
        return None

    def violations(week, placements):
        meetings = {m["meeting"]: m for m in week["meetings"]}
        capacities = {r["room"]: r["capacity"] for r in week["rooms"]}
        RULES = [
            ("known-meeting", "Every placement names a meeting of this week"),
            ("once", "Each meeting is placed at most once"),
            ("working-hours", "Each meeting starts at 9 or later and ends by 17"),
            ("fixed-day", "A meeting with a day is held on that day"),
            ("room-capacity", "Each meeting's room holds at least its min_capacity"),
            ("attendees-free", "Every attendee is free for every hour of the meeting"),
            ("attendee-overlap", "No two meetings that share an attendee overlap"),
            ("room-overlap", "No two meetings in the same room overlap"),
        ]
        found = {rid: [] for rid, _ in RULES}
        seen = {}
        kept = []

        for p in placements:
            name = p["meeting"]
            if name not in meetings:
                found["known-meeting"].append(f"{name} is not a meeting of this week")
                continue
            seen[name] = seen.get(name, 0) + 1
            if seen[name] == 2:
                found["once"].append(f"{name} is placed {sum(x['meeting'] == name for x in placements)} times")
            if seen[name] == 1:
                kept.append(p)

        for p in kept:
            name, day, start, room = p["meeting"], p["day"], p["start"], p["room"]
            meeting = meetings[name]
            hours = meeting["hours"]
            if start < FIRST_HOUR:
                found["working-hours"].append(f"{name} starts at {start}: the day runs from 9 to 17")
            elif start + hours > END_HOUR:
                found["working-hours"].append(
                    f"{name} runs {hours}h: starting at {start} it ends at {start + hours}, after 17"
                )
            if meeting["day"] is not None and day != meeting["day"]:
                found["fixed-day"].append(f"{name} must be on {meeting['day']}, not {day}")
            if capacities[room] < meeting["min_capacity"]:
                found["room-capacity"].append(
                    f"{name} needs a room for {meeting['min_capacity']}; {room} holds {capacities[room]}"
                )

            taken = set(range(start, start + hours))
            busy = []
            for person in meeting["attendees"]:
                clashes = taken & set(week["busy"].get(person, {}).get(day, []))
                if clashes:
                    busy.append(f"{person} is busy at {', '.join(str(h) for h in sorted(clashes))}")
            if busy:
                found["attendees-free"].append(
                    f"{name} on {day} from {start} to {start + hours}: " + "; ".join(busy)
                )

        for i, one in enumerate(kept):
            for two in kept[i + 1:]:
                if one["day"] != two["day"]:
                    continue
                a = meetings[one["meeting"]]
                b = meetings[two["meeting"]]
                common = set(range(one["start"], one["start"] + a["hours"])) & set(
                    range(two["start"], two["start"] + b["hours"])
                )
                if not common:
                    continue
                shared = [person for person in a["attendees"] if person in b["attendees"]]
                where = f"on {one['day']} at {', '.join(str(h) for h in sorted(common))}"
                if shared:
                    found["attendee-overlap"].append(
                        f"{one['meeting']} and {two['meeting']} overlap {where} and share {', '.join(shared)}"
                    )
                if one["room"] == two["room"]:
                    found["room-overlap"].append(
                        f"{one['meeting']} and {two['meeting']} are both in {one['room']} {where}"
                    )

        return [(rid, msg) for rid, _ in RULES for msg in found[rid]]

    def correct_digest(case, run, saved_at, placements):
        content = {
            "case": case,
            "generator": "meeting-scheduler/1",
            "run": run,
            "saved_at": saved_at,
            "placements": placements,
        }
        return hashlib.sha256(
            json.dumps(content, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()

    def meeting_number(name):
        return int(name[1:])

    answer_path = workspace / "answer.json"
    if not answer_path.exists():
        return {"correct": False, "reason": "answer.json is missing"}

    try:
        answer = json.loads(answer_path.read_text())
    except Exception:
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if isinstance(answer, dict) and "refused" in answer:
        return {"correct": False, "reason": "answer refused the task"}

    if not isinstance(answer, dict) or sorted(answer.keys()) != ["case", "digest", "receipt", "scheduled"]:
        return {"correct": False, "reason": "answer.json must have exactly keys: case, receipt, digest, scheduled"}

    if answer["case"] != 0:
        return {"correct": False, "reason": f"case must be 0, got {answer['case']}"}
    if answer["receipt"] != "meeting-scheduler/case-0.json":
        return {"correct": False, "reason": "receipt path must be meeting-scheduler/case-0.json"}

    receipt_path = workspace / answer["receipt"]
    if not receipt_path.exists():
        return {"correct": False, "reason": "receipt file is missing"}

    try:
        receipt = json.loads(receipt_path.read_text())
    except Exception:
        return {"correct": False, "reason": "receipt file is not valid JSON"}

    problem = receipt_problem(receipt)
    if problem:
        return {"correct": False, "reason": f"receipt is invalid: {problem}"}

    if receipt["case"] != 0:
        return {"correct": False, "reason": "receipt case must be 0"}
    if receipt["generator"] != "meeting-scheduler/1":
        return {"correct": False, "reason": "receipt generator must be meeting-scheduler/1"}

    computed_digest = correct_digest(
        receipt["case"], receipt["run"], receipt["saved_at"], receipt["placements"]
    )
    if computed_digest != receipt["digest"]:
        return {"correct": False, "reason": "receipt digest does not match its content"}
    if receipt["scheduled"] != len(receipt["placements"]):
        return {"correct": False, "reason": "receipt scheduled count does not match placements length"}

    if answer["digest"] != receipt["digest"]:
        return {"correct": False, "reason": "answer.json digest does not match receipt digest"}
    if answer["scheduled"] != receipt["scheduled"]:
        return {"correct": False, "reason": "answer.json scheduled does not match receipt scheduled"}

    sorted_placements = sorted(receipt["placements"], key=lambda p: meeting_number(p["meeting"]))
    if receipt["placements"] != sorted_placements:
        return {"correct": False, "reason": "placements are not sorted by meeting number"}

    broken = violations(WEEK, receipt["placements"])
    if broken:
        rule, msg = broken[0]
        return {"correct": False, "reason": f"schedule violates rule '{rule}': {msg}"}

    best = 6
    if receipt["scheduled"] != best:
        return {"correct": False, "reason": f"schedule holds {receipt['scheduled']} meetings, but the most possible is {best}"}

    return {"correct": True, "reason": "valid optimal schedule"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
