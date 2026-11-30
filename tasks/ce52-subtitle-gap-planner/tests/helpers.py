from slimconfig import build_output, plain_output

from contract import PinOutput, ReadOutput, RepairInput, RepairOutput, SaveInput
from plugin.pin_case import pin_case
from plugin.read_cues import read_cues
from plugin.save_repair import save_repair

TASK = {"case_id": "tutorial", "offset_ms": -1500, "duration_ms": 10000, "gap_ms": 0}
EXPECTED = [
    {"id": "s2", "start_ms": 0, "end_ms": 1500, "text": "Welcome back."},
    {"id": "s3", "start_ms": 7500, "end_ms": 10000, "text": "See you tomorrow."},
]


def roundtrip(value, cls):
    return build_output(plain_output(value), cls)


def start(workspace, task=None):
    value = build_output(task or TASK, RepairInput)
    pin = roundtrip(pin_case(value, workspace), PinOutput)
    read = roundtrip(read_cues(value, workspace), ReadOutput)
    return value, pin, read


def solve_candidates(candidates, gap):
    kept, dropped = [], []
    last_end = None
    for cue in candidates:
        row = dict(cue)
        if last_end is not None:
            row["start_ms"] = max(row["start_ms"], last_end + gap)
        if row["start_ms"] < row["end_ms"]:
            kept.append(row)
            last_end = row["end_ms"]
        else:
            dropped.append(row["id"])
    return kept, dropped


def save(workspace, value, read, subtitles=None, dropped=None):
    planned, discarded = solve_candidates(plain_output(read)["candidates"], value.gap_ms)
    if subtitles is None:
        subtitles = planned
    if dropped is None:
        dropped = discarded
    given = build_output(
        {"run": read.run, "task": plain_output(value), "subtitles": subtitles, "dropped_ids": dropped}, SaveInput
    )
    output = roundtrip(save_repair(given, workspace), RepairOutput)
    return given, output
