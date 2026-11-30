from slimconfig import build_output, plain_output

from contract import ReconstructInput, SaveInput
from plugin.pin_fragments import pin_fragments
from plugin.read_fragments import read_fragments
from plugin.save_reconstruction import save_reconstruction

TUTORIAL = {
    "size": 6,
    "fragments": [
        {"id": "tail", "offset": 3, "data_hex": "444546"},
        {"id": "head", "offset": 0, "data_hex": "41424344"},
    ],
}
GAPS = {
    "size": 8,
    "fragments": [{"id": "right", "offset": 6, "data_hex": "feff"}, {"id": "left", "offset": 0, "data_hex": "0001"}],
}
CONFLICT = {
    "size": 6,
    "fragments": [
        {"id": "first", "offset": 0, "data_hex": "10111213"},
        {"id": "second", "offset": 2, "data_hex": "9913"},
    ],
}


def solve(task):
    # Scripted LOCAL baseline, never imported by production tools or verifier.
    cells = [-1] * task["size"]
    for fragment in task["fragments"]:
        for j in range(0, len(fragment["data_hex"]), 2):
            i = fragment["offset"] + j // 2
            byte = int(fragment["data_hex"][j : j + 2], 16)
            if cells[i] == -1:
                cells[i] = byte
            elif cells[i] != byte:
                cells[i] = -2
    groups = {}
    for name, sentinel in (("missing", -1), ("conflicts", -2)):
        spans = []
        i = 0
        while i < len(cells):
            if cells[i] != sentinel:
                i += 1
                continue
            start = i
            while i < len(cells) and cells[i] == sentinel:
                i += 1
            spans.append({"start": start, "end": i})
        groups[name] = spans
    return {
        "cells": cells,
        **groups,
        "status": "conflict" if -2 in cells else "incomplete" if -1 in cells else "complete",
    }


def start(workspace, task=None):
    value = build_output(TUTORIAL if task is None else task, ReconstructInput)
    pin = pin_fragments(value, workspace)
    read = read_fragments(value, workspace)
    return value, pin, read


def save(workspace, value, read, answer=None):
    data = {"run": read.run, "task": plain_output(value), **(solve(plain_output(value)) if answer is None else answer)}
    proposal = build_output(data, SaveInput)
    return proposal, save_reconstruction(proposal, workspace)
