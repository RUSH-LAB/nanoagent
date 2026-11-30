"""Handwritten local smoke; no LLM, no network, not a hosted model attempt."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from slimconfig import build_output, plain_output

from contract import ReconstructInput, SaveInput
from plugin.pin_fragments import pin_fragments
from plugin.read_fragments import read_fragments
from plugin.save_reconstruction import save_reconstruction
from verifier.task import verify_task


def main():
    task = {
        "size": 6,
        "fragments": [
            {"id": "tail", "offset": 3, "data_hex": "444546"},
            {"id": "head", "offset": 0, "data_hex": "41424344"},
        ],
    }
    with TemporaryDirectory() as name:
        workspace = Path(name)
        value = build_output(task, ReconstructInput)
        pin = pin_fragments(value, workspace)
        read = read_fragments(value, workspace)
        proposal = {
            "run": read.run,
            "task": task,
            "status": "complete",
            "cells": [65, 66, 67, 68, 69, 70],
            "missing": [],
            "conflicts": [],
        }
        output = save_reconstruction(build_output(proposal, SaveInput), workspace)
        verdict = verify_task(value, output, pin, workspace)
        assert verdict["valid"], verdict
        assert (workspace / "reconstructions" / (read.run + ".bin")).read_bytes() == b"ABCDEF"
        print(
            json.dumps(
                {
                    "kind": "scripted local smoke; no model",
                    "input": task,
                    "artifact": plain_output(output),
                    "verdict": verdict,
                },
                indent=2,
            )
        )
        print("PASS: saved binary is ABCDEF and the independent verifier accepted it. No model calls.")


if __name__ == "__main__":
    main()
