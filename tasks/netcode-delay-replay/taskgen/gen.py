"""Writes netcode-delay-replay's five cases (the server's shot log and the target's position history as CSV), the
verifiers, and checks that every plausible mistake changes some case: python3 gen.py <repo>"""

import json
import math
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/netcode-delay-replay"
sys.path.insert(0, str(TASK / "verifiers"))
import shots  # noqa: E402

LINE = [(t, t, 0) for t in range(0, 1001, 100)]
STRAFE = [(0, 0, 0), (50, 15, 5), (100, 30, 10), (150, 40, 23), (200, 45, 45), (250, 45, 70), (300, 40, 95),
          (350, 30, 115), (400, 15, 130), (450, 0, 140), (500, -15, 145), (550, -30, 145), (600, -45, 140)]
PEEK = [(1200, 400, 300), (1250, 400, 300), (1300, 433, 300), (1350, 466, 301), (1400, 500, 303), (1450, 500, 303)]
ARENA = [(t, x, y) for t, x, y in [(5000, -1200, 840), (5064, -1150, 860), (5128, -1095, 885), (5192, -1037, 913),
                                   (5256, -980, 940), (5320, -931, 958), (5384, -890, 965), (5448, -862, 961),
                                   (5512, -845, 947), (5576, -838, 925)]]

# Each case: history, shots (id, received, latency, aim x, aim y), delay, max rewind, radius, prompt.
CASES = {
    "001": (LINE, [("N", 50, 0, 0, 0), ("H", 380, 130, 150, 0), ("A", 400, 80, 225, 0), ("B", 410, 20, 290, 0),
                   ("C", 420, 150, 180, 0), ("D", 430, 60, 400, 0), ("E", 440, 300, 40, 0), ("G", 450, 200, 150, 0)],
            100, 300, 10,
            "A player swears they landed shots that the server didn't count. I pulled the shot log and the target's "
            "position history for that round. Our servers run a 100 ms interpolation delay, rewind at most 300 ms, "
            "and the hit radius is 10 units. Which shots should have hit, and which one hit first in game time?"),
    "002": (STRAFE, [("s1", 200, 25, 35, 23), ("s2", 300, 40, 50, 52), ("s3", 380, 150, 43, 37), ("s4", 400, 160, 44, 41),
                     ("s5", 600, 25, -16, 145), ("s6", 700, 0, -45, 140)],
            50, 200, 6,
            "Can you redo the lag compensation for these six shots by hand? Server settings: 50 ms interp delay, "
            "max rewind 200 ms, hitbox radius 6. I want to know which ones register as hits and which hit is the "
            "earliest in game time, the log and the target track are attached."),
    "003": (PEEK, [("k1", 1300, 20, 400, 305), ("k2", 1420, 90, 431, 300), ("k3", 1440, 260, 400, 300),
                   ("k4", 1500, 40, 455, 298), ("k5", 1620, 30, 500, 303)],
            80, 300, 4,
            "QA says none of the shots in this peek test should register. Settings are 80ms interpolation, 300ms max "
            "rewind, radius 4. Shot log and the peeker's position history attached, can you confirm whether any of "
            "them hit and which would be first?"),
    "004": (LINE, [("p1", 600, 50, 450, 0), ("p2", 640, 90, 450, 6), ("p3", 700, 200, 400, 0), ("p4", 760, 110, 550, 8),
                   ("p5", 1130, 30, 1000, 0), ("p6", 1150, 40, 1000, 0)],
            100, 300, 8,
            "Two players are arguing over who got the kill. Interp delay is 100 ms, the server rewinds at most 300 ms "
            "and the hit radius is 8. From the attached shot log and target history, which shots hit, and which hit "
            "came first in game time?"),
    "005": (ARENA, [("f01", 5250, 60, -1102, 885), ("f02", 5262, 45, -1010, 930), ("f03", 5301, 140, -1150, 880),
                    ("f04", 5340, 70, -1040, 904), ("f05", 5388, 35, -950, 950), ("f06", 5420, 20, -905, 950),
                    ("f07", 5455, 160, -985, 945), ("f08", 5490, 55, -892, 940), ("f09", 5530, 30, -870, 980),
                    ("f10", 5610, 90, -862, 961), ("f11", 5700, 30, -838, 925), ("f12", 5705, 10, -840, 930)],
            100, 250, 30,
            "Post-match review: here's the full shot log against one player and their tracked positions (units are "
            "cm). Servers ran with 100 ms interpolation delay, 250 ms max rewind and a 30 cm hit radius. Work out "
            "which shots hit after lag compensation and which hit landed first in game time."),
}

VERIFIER = '''"""Use case {n} of netcode-delay-replay."""

from shots import check_shots, judged

# The server's settings the person gives: interpolation delay and maximum rewind in ms, hit radius in units.
DELAY_MS, MAX_REWIND_MS, RADIUS = {delay}, {cap}, {radius}
EXPECTED = judged("{n}", DELAY_MS, MAX_REWIND_MS, RADIUS)


def check(run):
    return check_shots(run, EXPECTED)
'''

for n, (history, log, delay, cap, radius, prompt) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "target_history.csv").write_text("tick_ms,x,y\n" + "".join(f"{t},{x},{y}\n" for t, x, y in history))
    assert [s[1] for s in log] == sorted(s[1] for s in log), n
    (folder / "shots.csv").write_text("shot_id,received_ms,latency_ms,aim_x,aim_y\n"
                                      + "".join(",".join(map(str, s)) + "\n" for s in log))
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, delay=delay, cap=cap, radius=radius))
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
            "files": {name: f"use-cases/files/{n}/{name}" for name in ("shots.csv", "target_history.csv")}}
    (TASK / "use-cases").mkdir(exist_ok=True)
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n")


def misread(history, log, delay, cap, radius, *, no_delay=False, round_trip=False, cap_inclusive=False, no_cap=False,
            hold=False, clamp=False, strict=False, rounding="half_up", first="rewind", no_rewind=False):
    hits = []
    for shot_id, received, latency, ax, ay in log:
        back = latency * (2 if round_trip else 1) + (0 if no_delay else delay)
        rewind = received if no_rewind else received - back
        if not no_cap and not no_rewind and (back >= cap if cap_inclusive else back > cap):
            continue
        t0, t1 = history[0][0], history[-1][0]
        if rewind < t0 and not clamp or rewind > t1 and not hold:
            continue
        at = min(max(rewind, t0), t1)
        before = max(p for p in history if p[0] <= at)
        after = min((p for p in history if p[0] > at), default=before)
        f = 0 if after is before else (at - before[0]) / (after[0] - before[0])
        rnd = {"half_up": lambda v: math.floor(v + 0.5), "trunc": math.trunc, "away": lambda v: math.copysign(
            math.floor(abs(v) + 0.5), v), "even": round}[rounding]
        x, y = (rnd(before[i] + (after[i] - before[i]) * f) for i in (1, 2))
        d = (ax - x) ** 2 + (ay - y) ** 2
        if d < radius ** 2 or d == radius ** 2 and not strict:
            hits.append((rewind, shot_id))
    if not hits:
        lead = "none"
    elif first == "rewind":
        lead = min(hits, key=lambda h: h[0])[1]
    elif first == "tie_later":
        lead = min(reversed(hits), key=lambda h: h[0])[1]
    else:
        lead = hits[0][1]
    return [f"Hits: {', '.join(i for _, i in hits) or 'none'}", f"First hit: {lead}"]


MISTAKES = {"the interpolation delay not subtracted": {"no_delay": True}, "latency counted both ways": {"round_trip": True},
            "a rewind of exactly the cap too old": {"cap_inclusive": True}, "no rewind cap": {"no_cap": True},
            "past the last tick held": {"hold": True}, "before the first tick clamped": {"clamp": True},
            "a hit at exactly the radius missed": {"strict": True}, "positions truncated": {"rounding": "trunc"},
            "halves rounded away from zero": {"rounding": "away"}, "halves rounded to even": {"rounding": "even"},
            "first hit the first received": {"first": "log"}, "a tie for first to the later": {"first": "tie_later"},
            "no lag compensation": {"no_rewind": True}}
bad = False
for n, c in CASES.items():
    expected = shots.judged(n, *c[2:5])
    assert expected == misread(*c[:5]), (n, expected, misread(*c[:5]))
    print(n, expected)
for mistake, kw in MISTAKES.items():
    changed = [n for n, c in CASES.items() if misread(*c[:5], **kw) != misread(*c[:5])]
    print(f"{mistake:42} {' '.join(changed) or 'NONE'}")
    bad |= not changed
sys.exit(1 if bad else 0)
