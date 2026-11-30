"""Scripted handwritten local smoke, no model calls."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from slimconfig import build_output, plain_output

from contract import ReplayInput, SaveInput
from verifier.task import verify_task

from .pin_level import pin_level
from .read_level import read_level
from .save_replay import save_replay


def main():
    task = {"case_id": "tutorial", "actions": ["R", "R", "R", "R"]}
    with TemporaryDirectory() as name:
        workspace = Path(name)
        value = build_output(task, ReplayInput)
        pin = pin_level(value, workspace)
        read = read_level(value, workspace)
        data = {
            "run": read.run,
            "task": task,
            "x": 5,
            "y": 1,
            "keys": 0,
            "coins": 1,
            "escaped": True,
            "grid": ["#######", "#....E#", "#..#..#", "#C....#", "#######"],
            "invalid_actions": [],
        }
        output = save_replay(build_output(data, SaveInput), workspace)
        verdict = verify_task(value, output, pin, workspace)
        assert verdict["valid"], verdict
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
        print("PASS: saved replay matches the handwritten escape state. No model calls.")


if __name__ == "__main__":
    main()
