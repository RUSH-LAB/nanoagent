"""Writes tasks/sz-free-slot-grid: python3 gen.py <repo>. Each case is a person's day, meeting length, start-time
grid and calendar, said in the message. The verifier recomputes the slots with slots.py (the student's expected());
this script checks them against the student's own solver too, and that each plausible mistake changes some case."""

import json
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

REPO = Path(sys.argv[1]).resolve()
STUDENT = REPO / "submissions/sz-free-slot-grid"
OUT = REPO / "tasks/sz-free-slot-grid"
HERE = Path(__file__).resolve().parent

CASES = {
    "001": {
        "window": ["9:00", "17:00"], "length": 45, "step": 30,
        "blocked": [["10:00", "10:30"], ["10:15", "11:00"], ["12:30", "12:30"], ["14:00", "15:00"], ["15:00", "15:30"],
                    ["16:00", "16:30"]],
        "prompt": "Trying to find times to offer a client for a 45 minute call tomorrow. I'm working 9am to 5pm, and our "
                  "booking page only offers start times on the hour and the half hour. Already in my calendar: standup "
                  "10 to 10:30, a design review that runs 10:15 to 11, a reminder at 12:30 that has no length, a "
                  "workshop 2 to 3, a one-on-one from 3 to 3:30, and the school run 4 to 4:30. Which slots can I give "
                  "them?",
    },
    "002": {
        "window": ["13:10", "17:30"], "length": 40, "step": 20,
        "blocked": [["13:30", "14:10"], ["14:50", "15:30"], ["16:10", "16:50"]],
        "prompt": "I run a physio clinic. My afternoon session starts at 1:10 and appointments can start every 20 "
                  "minutes from then, until I finish at 5:30. A new patient needs a 40 minute assessment. Booked so far "
                  "are 1:30 to 2:10, 2:50 to 3:30, and a team meeting 4:10 to 4:50. What can I offer them?",
    },
    "003": {
        "window": ["11:00", "15:00"], "length": 25, "step": 30,
        "blocked": [["10:00", "12:15"], ["13:00", "13:30"], ["13:30", "14:05"], ["14:55", "15:30"]],
        "prompt": "Our band needs a soundcheck at the venue on Saturday and it takes us 25 minutes. The venue has the "
                  "stage free for soundchecks from 11am to 3pm, and they only start them every half hour from 11. "
                  "Already taken: the headliner from 10 to 12:15, the crew's lunch 1 to 1:30, another band 1:30 to "
                  "2:05, and the stage closes for a safety check 2:55 to 3:30. Which slots could we ask for?",
    },
    "004": {
        "window": ["8:30", "18:00"], "length": 90, "step": 15,
        "blocked": [["9:00", "10:00"], ["11:45", "12:30"], ["13:15", "13:15"], ["14:00", "15:30"], ["17:00", "17:15"]],
        "prompt": "I want to fit a 90 minute focus block into Thursday. I'm in from 8:30 to 6 and I start things on the "
                  "quarter hour. The calendar has a team meeting 9 to 10, lunch with a vendor 11:45 to 12:30, a "
                  "reminder to call the dentist at 1:15 with no duration, the quarterly review 2 to 3:30, and a quick "
                  "sync 5 to 5:15. Where could the block go?",
    },
    "005": {
        "window": ["8:40", "18:00"], "length": 50, "step": 30,
        "blocked": [["9:00", "10:30"], ["11:10", "12:00"], ["12:00", "12:20"], ["15:15", "17:00"]],
        "prompt": "Our lab's mass spec can be booked in runs that start every 30 minutes from 8:40, when it comes out "
                  "of calibration, until it shuts down at 6pm. My run takes 50 minutes. Others have it booked 9 to "
                  "10:30, 11:10 to 12, 12 to 12:20, and 3:15 to 5. When could I run?",
    },
}

VERIFIER = '''"""Verifier for sz-free-slot-grid case {n}: the open slots and their total (slots.py)."""

from slots import answer, check_answer

# What the message says: the free window, the meeting's minutes, the start-time step and the calendar's entries.
WINDOW = {window!r}
LENGTH = {length!r}
STEP = {step!r}
BLOCKED = {blocked!r}
EXPECTED = answer(WINDOW, LENGTH, STEP, BLOCKED)


def check(run):
    return check_answer(run, EXPECTED)
'''

sys.path[:0] = [str(HERE), str(STUDENT), str(STUDENT / "src")]
import slots  # noqa: E402
from plugin.operation import solve  # noqa: E402

shutil.copy(HERE / "slots.py", OUT / "verifiers/slots.py")
for n, spec in CASES.items():
    args = (spec["window"], spec["length"], spec["step"], spec["blocked"])
    want = slots.answer(*args)
    m = slots.minutes
    value = SimpleNamespace(window_start=m(spec["window"][0]), window_end=m(spec["window"][1]), length=spec["length"],
                            step=spec["step"], blocked=[SimpleNamespace(start=m(a), end=m(b)) for a, b in spec["blocked"]])
    rows, total = solve(value)
    assert [(r["start"], r["end"]) for r in rows] == slots.expected(*args) and total == len(rows), n
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py"}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, window=tuple(spec["window"]), length=spec["length"], step=spec["step"],
                                                                 blocked=[tuple(b) for b in spec["blocked"]]), encoding="utf-8")
    print(n, want)


def wrong(spec, *, touching=False, zero=False, strict_end=False, clock_grid=False, start_only=False):
    """The slots under one plausible mistake."""
    m = slots.minutes
    lo, hi = map(m, spec["window"])
    blocks = [(m(a), m(b)) for a, b in spec["blocked"]]
    found = []
    for start in range(lo, hi + 1):
        end = start + spec["length"]
        if (start % spec["step"] if clock_grid else (start - lo) % spec["step"]) or (end >= hi if strict_end else end > hi):
            continue
        hit = False
        for a, b in blocks:
            if a == b:
                hit |= zero and start <= a < end
            elif start_only:
                hit |= a <= start < b
            else:
                hit |= (start <= b and end >= a) if touching else (start < b and end > a)
        if not hit:
            found.append((start, end))
    return [f"{slots.clock(a)}-{slots.clock(b)}" for a, b in found] + [f"Total: {len(found)}"]


for mistake in ["touching", "zero", "strict_end", "clock_grid", "start_only"]:
    changed = [n for n, spec in CASES.items()
               if wrong(spec, **{mistake: True}) != slots.answer(spec["window"], spec["length"], spec["step"], spec["blocked"])]
    print(f"{mistake}: changes cases {changed}")
    assert changed, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
