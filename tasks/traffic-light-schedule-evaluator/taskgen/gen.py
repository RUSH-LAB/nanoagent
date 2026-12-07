"""Writes traffic-light-schedule-evaluator's timing sheet, arrival log, use cases and verifiers, and checks that no
case is degenerate.

python3 gen.py <task folder>
"""

import csv
import json
import math
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import crossings  # noqa: E402
from contract import ArrivalEvaluation  # noqa: E402
from crossings import FILES, answer, arrival_log, clock, seconds, timing_sheet  # noqa: E402

ONE_SIGNALS = [("Main & 3rd", "7:00:00", 20, 5, 15), ("Oak & 9th", "7:00:07", 10, 3, 7)]
ONE = [("car 1", "Main & 3rd", "7:00:00"), ("car 2", "Oak & 9th", "7:00:17"), ("car 3", "Main & 3rd", "7:00:25"),
       ("car 4", "Oak & 9th", "7:00:07"), ("car 5", "Main & 3rd", "7:00:40"), ("car 6", "Oak & 9th", "7:00:26"),
       ("car 7", "Main & 3rd", "7:01:00"), ("car 8", "Oak & 9th", "7:00:37"), ("car 9", "Main & 3rd", "7:01:19"),
       ("car 10", "Oak & 9th", "7:00:47"), ("car 11", "Main & 3rd", "7:01:20"), ("car 12", "Oak & 9th", "7:00:20")]
TWO_SIGNALS = [("5th Ave & Pine St", "6:45:30", 45, 4, 41), ("Harbor Blvd & 2nd St", "6:45:12", 25, 5, 30),
               ("Elm St & Cross Rd", "6:45:00", 8, 2, 10)]
TWO_OLD = [("bus-101", 0, 31), ("bus-102", 1, 40), ("car-7", 2, 8), ("car-8", 2, 10), ("bus-103", 0, 75),
           ("truck-2", 1, 72), ("car-9", 2, 19), ("bus-104", 0, 120), ("truck-3", 1, 3), ("car-10", 2, 400),
           ("bus-105", 0, 0), ("truck-4", 1, 132)]
TWO = [(v, TWO_SIGNALS[i][0], clock(seconds("6:45:00") + t).lstrip("0")) for v, i, t in TWO_OLD]
THREE_SIGNALS = [("North Gate", "8:15:50", 12, 3, 15)]
THREE = [(f"v{n}", "North Gate", t) for n, t in enumerate(["8:15:10", "8:15:35", "8:15:49", "8:15:50", "8:16:02"], 1)]
FOUR_SIGNALS = [("X1", "12:01:40", 30, 5, 25)]
FOUR = [(f"p{n}", "X1", t) for n, t in enumerate(["12:02:10", "12:02:15", "12:02:40", "12:02:39", "12:02:09",
                                                  "12:02:14"], 1)]
FIVE_SIGNALS = [("Route 9 & Mill Rd", "6:00:00", 50, 4, 36)]
FIVE = [(f"bus {n}", "Route 9 & Mill Rd", t) for n, t in [(14, "14:37:12"), (22, "14:37:55"), (31, "17:02:03"),
                                                          (40, "17:58:30")]]


def told(arrivals):
    return ", ".join(f"{v} at {t}" for v, _, t in arrivals)


def write(case, name, header, rows):
    with (FILES / case / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)


(FILES / "002").mkdir(parents=True, exist_ok=True)
write("002", "AM_peak_timings.csv", ["Intersection", "Green start", "Green (s)", "Yellow (s)", "Red (s)"], TWO_SIGNALS)
write("002", "gps_arrivals.csv", ["Vehicle", "Intersection", "Arrived"], TWO)

CASES = {
    "001": (ONE_SIGNALS, ONE,
            "Hey, could you check some signal timing for me? Two intersections. Main & 3rd goes green at 7:00:00 and"
            " runs 20 s green, 5 s yellow, 15 s red. Oak & 9th goes green at 7:00:07 with 10 s green, 3 s yellow, 7 s"
            " red. Arrivals at Main & 3rd: " + told(ONE[0::2]) + ". At Oak & 9th: " + told(ONE[1::2]) + ". For each"
            " car I need what light it hit and when it could actually go."),
    "002": ("files", None,
            "I'm doing a transit delay study. The AM peak signal timings from the city are attached, and so is the GPS"
            " log of when our vehicles reached each light. For each vehicle, what color did it hit, when could it"
            " cross, and how long did it wait? Same order as the log please."),
    "003": (THREE_SIGNALS, THREE,
            "North Gate light: green begins at 8:15:50, then 12 s green, 3 s yellow and 15 s red, repeating all"
            " morning. Cars came at " + told(THREE) + ". Some showed up before 8:15:50, which I'm not sure how to"
            " handle. What did each one get?"),
    "004": (FOUR_SIGNALS, FOUR,
            "Quick one about the X1 crossing signal: green from 12:01:40, then 30 s green, 5 s yellow, 25 s red."
            " Pedestrians arrived as " + told(FOUR) + ". I want to see the ones right on the changeovers."),
    "005": (FIVE_SIGNALS, FIVE,
            "The Route 9 & Mill Rd signal runs one fixed plan all day: green comes on at 6:00:00, then 50 s green, 4 s"
            " yellow, 36 s red. Our buses got there at " + told(FIVE) + ". How long did each one sit at the light?"),
}

inputs = {}
for case, (signals, arrivals, prompt) in CASES.items():
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}
    if signals == "files":
        use["files"] = {n: f"use-cases/files/002/{n}" for n in ["AM_peak_timings.csv", "gps_arrivals.csv"]}
        signals, arrivals = timing_sheet("002", "AM_peak_timings.csv"), arrival_log("002", "gps_arrivals.csv")
        body = ('SIGNALS = timing_sheet("002", "AM_peak_timings.csv")\nARRIVALS = arrival_log("002", "gps_arrivals.csv")\n'
                "EXPECTED = answer(SIGNALS, ARRIVALS)\n")
        names = "answer, arrival_log, check_answer, timing_sheet"
    else:
        for v, _, t in arrivals:
            assert f"{v} at {t}" in prompt, (case, v)
        body = ("# The signal timings (intersection, green start, green, yellow, red seconds) and arrivals the prompt"
                " states.\n" f"SIGNALS = {signals!r}\nARRIVALS = [\n" + "".join(f"    {a!r},\n" for a in arrivals)
                + "]\nEXPECTED = answer(SIGNALS, ARRIVALS)\n")
        names = "answer, check_answer"
    inputs[case] = (signals, arrivals)
    (task / f"use-cases/{case}.json").write_text(json.dumps(use, indent=2, ensure_ascii=False) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of traffic-light-schedule-evaluator: each arrival\'s light, crossing time and wait."""\n\n'
        f"from crossings import {names}\n\n{body}\n\ndef check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, answer(signals, arrivals))


def changes(label, evaluate):
    def mistaken(signals, arrivals):
        saved = crossings.evaluate_arrival
        crossings.evaluate_arrival = evaluate
        try:
            return answer(signals, arrivals)
        finally:
            crossings.evaluate_arrival = saved
    found = [case for case, args in inputs.items() if mistaken(*args) != answer(*args)]
    assert found, label
    print(f"{label}: changes cases {found}")


def variant(go_on_yellow=False, boundary_early=False, yellow_skip=False, truncated=False, phase_end=False):
    def evaluate(s, a):
        cycle = s.green_seconds + s.yellow_seconds + s.red_seconds
        offset = a.arrival_time - s.cycle_start
        position = int(math.fmod(offset, cycle)) if truncated else offset % cycle
        green, yellow = s.green_seconds, s.green_seconds + s.yellow_seconds
        if (position <= green if boundary_early else position < green) or (go_on_yellow and position < yellow):
            color, cross = ("green" if position < green else "yellow"), a.arrival_time
        elif position <= yellow if boundary_early else position < yellow:
            color = "yellow"
            cross = a.arrival_time + (s.red_seconds if yellow_skip else cycle - position)
        else:
            color, cross = "red", a.arrival_time + cycle - position
        if phase_end and color == "yellow":
            cross = a.arrival_time + yellow - position
        return ArrivalEvaluation(
            a.arrival_id, a.intersection_id, a.arrival_time, color, color == "green", cross, cross - a.arrival_time)
    return evaluate


changes("going on yellow", variant(go_on_yellow=True))
changes("a changeover second given to the phase before", variant(boundary_early=True))
changes("waiting only the red after a yellow", variant(yellow_skip=True))
changes("remainder truncated toward zero before the green start", variant(truncated=True))
changes("crossing when the yellow ends", variant(phase_end=True))
