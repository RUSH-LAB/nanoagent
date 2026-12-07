"""Checks that no case is degenerate: each plausible mistake, written as another repair, changes at least one case's
result. Run from tasks/ce52-subtitle-timeline-repairer/verifiers."""

import importlib
import sys

sys.path.insert(0, ".")
import srt  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RIGHT = {case: importlib.import_module(f"verifier_{case}").EXPECTED for case in CASES}
ARGS = {
    "001": ("episode3_clip.srt", 1500, 30000, 100),
    "002": ("sourdough.srt", -2500, 60000, 80),
    "003": ("trailer_en.srt", 400, 15000, 0),
    "004": ("harbor_lights_s02e05.srt", -45000, 40000, 200),
    "005": ("preshow_announcement.srt", 0, 20000, 500),
}


def repair(task, cues, last_any=False, keep_equal=False, sort=False, gap=True, move_end=False, clip_low=True):
    kept, dropped, last = [], [], None
    for cue in sorted(cues, key=lambda c: c["start_ms"]) if sort else cues:
        a, b = cue["start_ms"] + task["offset_ms"], cue["end_ms"] + task["offset_ms"]
        a = min(max(a, 0) if clip_low else a, task["duration_ms"])
        b = min(max(b, 0) if clip_low else b, task["duration_ms"])
        if last is not None and gap and a < last + task["gap_ms"]:
            shift = last + task["gap_ms"] - a
            a += shift
            if move_end:
                b = min(b + shift, task["duration_ms"])
        if a < b or (keep_equal and a == b):
            kept.append({**cue, "start_ms": a, "end_ms": b})
            last = b
        else:
            dropped.append(cue["id"])
            if last_any:
                last = b
    return [], kept, dropped


def mistake(name, **options):
    saved = srt.repair
    srt.repair = lambda task, cues: repair(task, cues, **options)
    try:
        got = {case: srt.expected(case, *ARGS[case]) for case in CASES}
    finally:
        srt.repair = saved
    changed = [case for case in CASES if got[case] != RIGHT[case]]
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


assert all(srt.expected(case, *ARGS[case]) == RIGHT[case] for case in CASES)
assert {case: srt.expected(case, *ARGS[case]) for case in CASES} == {
    case: (lambda: (srt.__setattr__("repair", lambda t, c: repair(t, c)), srt.expected(case, *ARGS[case]))[1])()
    for case in CASES}, "the rewritten repair differs from the student's"
results = [
    mistake("a dropped cue counted as the previous cue", last_any=True),
    mistake("a cue whose start equals its end kept", keep_equal=True),
    mistake("cues sorted by start", sort=True),
    mistake("no gap pushed", gap=False),
    mistake("the end moved with the start", move_end=True),
    mistake("times below zero not clipped", clip_low=False),
]
print("ALL CHANGE A RESULT" if all(results) else "SOME MISTAKE CHANGES NOTHING")
